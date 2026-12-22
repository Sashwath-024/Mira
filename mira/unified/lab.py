"""Local Tk window. Separate membership from forced twenty-way ranking."""
import tkinter as tk
from tkinter.scrolledtext import ScrolledText
from queue import Queue,Empty
from threading import Thread

def main(neural=False):
    root=tk.Tk()
    title="Neural Lab" if neural else "Unified Lab"
    root.title("MIRA   /   "+title)
    root.geometry("820x715")
    root.minsize(715,660)
    bg="#f2f6f5"
    root.configure(bg=bg)
    def line(t,size=11,color="#123e3a"):
        w=tk.Label(root,text=t,anchor="w",justify="left",bg=bg,fg=color,
            wraplength=640,font=("Segoe UI",size))
        w.pack(fill="x",padx=28,pady=5)
        return w
    line("MIRA     /     "+title.upper()+"     •     PRIVATE RESEARCH",10)
    line("Check one reply",21)
    line("Paste a nonprivate answer with its formatting. Leave out the question, speaker and model selector. Your reply stays on this computer and is never saved by the lab.")
    box=ScrolledText(root,wrap="word",height=8,font=("Segoe UI",11),relief="flat",padx=14,pady=10)
    box.pack(fill="both",expand=True,padx=28,pady=8)
    bar=tk.Frame(root,bg=bg)
    bar.pack(fill="x",padx=28,pady=5)
    result=line("Waiting for a reply",16)
    line("Experimental version estimate for coding replies. The screen can reject known replies and assign names to unfamiliar models. A result cannot prove authorship." if neural else
         "The family screen can return GPT, Claude, Gemini or inconclusive. It can accept an unfamiliar model and cannot establish a release.",10)
    show=tk.BooleanVar(value=False)
    version=line("",14)
    line("The original identified 70 of 106 developer replies and 11 of 200 forms. Expanded identified 73 and 14. It keeps more known replies but can accept more outsiders. Neither validates ordinary chat." if neural else
         "The optional 20-way classifier always guesses. It got just 5 of 200 forms right and can disagree with the family check. The family filter learned from Grok examples and can still accept unfamiliar models.",10,"#854620")
    value=""
    def reveal():
        version.configure(text=("Forced guess   /   "+value) if show.get() and value else "")
    toggle=tk.Checkbutton(bar,text="Show 20-way guess",variable=show,command=reveal,bg=bg,fg="#194d46",font=("Segoe UI",11))
    toggle.pack(side="right")
    events=Queue()
    engines={}
    expanded=tk.BooleanVar(value=False)
    def clear_result():
        nonlocal value
        value=""
        reveal()
        result.configure(text="Waiting for a reply")
    def edit(event):
        if box.edit_modified():
            box.edit_modified(False)
            if str(box.cget("state"))=="normal":
                clear_result()
    box.bind("<<Modified>>",edit)
    if neural:
        mode=tk.Checkbutton(bar,text="Expanded (949)",variable=expanded,command=clear_result,
                            bg=bg,fg="#194d46",font=("Segoe UI",11))
        mode.pack(side="right")
    def worker(t,use_expanded):
        try:
            if neural:
                from .neural_lab import Detector
            else:
                from .predict import Detector
            if use_expanded not in engines:
                engines[use_expanded]=Detector(expanded=True) if use_expanded else Detector()
            events.put(engines[use_expanded].compare(t))
        except Exception:
            events.put(("Could not verify or run the local models.",""))
    def poll():
        nonlocal value
        try:
            text,value=events.get_nowait()
        except Empty:
            root.after(80,poll)
            return
        for b in controls:
            b.configure(state="normal")
        result.configure(text=text)
        reveal()
    def start():
        clear_result()
        t=box.get("1.0","end-1c")
        if not t.strip() or len(t)>32768:
            result.configure(text="Use 1 to 32,768 visible characters.")
            return
        result.configure(text="Comparing locally…")
        for b in controls:
            b.configure(state="disabled")
        Thread(target=worker,args=(t,expanded.get()),daemon=True).start()
        poll()
    def button(label,command):
        b=tk.Button(bar,text=label,command=command,bg="#125949",fg="white",padx=18,pady=6)
        b.pack(side="left",padx=(0,12))
        return b
    go=button("Compare",start)
    erase=button("Clear",lambda:box.delete("1.0","end"))
    controls=(go,erase,box,mode) if neural else (go,erase,box)
    root.mainloop()

if __name__=="__main__":
    main()
