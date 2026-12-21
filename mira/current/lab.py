"""A separate private research window. Never persist the pasted text."""
import tkinter as tk
from tkinter.scrolledtext import ScrolledText
from queue import Queue,Empty
from threading import Thread

MODES={
    "family":("Family check","GPT, Claude or Gemini. The filter declined 574 of 731 known chats and still accepted 131 of 600 Grok replies. On science it got 45 of 89 accepted answers right. It cannot verify a release."),
    "four":("4 versions","GPT-6.3 Astra, Claude Opus 5.5, Claude Fable 5.2 and Gemini 4 Neon. Always guesses one of these four. Trained on financial choices. No unknown filter."),
    "six":("6 versions","GPT-6 Luna, GPT-6.1 Sol, Claude Opus 5.5, Sonnet 5.5, Haiku 5.5 and Gemini 4 Argon. Always guesses one of these six. Trained on writing tasks. No unknown filter.")}

def main():
    root=tk.Tk()
    root.title("MIRA   /   Frontier Lab")
    root.geometry("790x670")
    root.minsize(705,630)
    bg="#f1f5f4"
    root.configure(bg=bg)
    def line(text,size=11,color="#13423d"):
        w=tk.Label(root,text=text,anchor="w",justify="left",wraplength=640,
                   bg=bg,fg=color,font=("Segoe UI",size))
        w.pack(fill="x",padx=28,pady=5)
        return w
    line("MIRA     /     FRONTIER LAB     •     PRIVATE RESEARCH",10)
    line("One reply at a time",20)
    line("Paste a nonprivate reply without the question or model name. Keep the original formatting. This app runs locally and saves no reply history.")
    mode=tk.StringVar(value="family")
    bar=tk.Frame(root,bg=bg)
    bar.pack(fill="x",padx=28,pady=6)
    note=line(MODES["family"][1],11,"#774322")
    note.configure(height=3)
    box=ScrolledText(root,wrap="word",height=7,font=("Segoe UI",11),relief="flat",padx=12,pady=10)
    box.pack(fill="both",expand=True,padx=28,pady=6)
    row=tk.Frame(root,bg=bg)
    row.pack(fill="x",padx=28,pady=5)
    result=line("Waiting for a reply",15)
    line("A resemblance cannot verify who wrote an answer. The version tests use separate candidate lists and can return different guesses.",10)
    events=Queue()
    engine=None
    def reset():
        note.configure(text=MODES[mode.get()][1])
        result.configure(text="Waiting for a reply")
    buttons=[]
    for k,(title,_) in MODES.items():
        b=tk.Radiobutton(bar,text=title,value=k,variable=mode,bg=bg,command=reset,font=("Segoe UI",11))
        b.pack(side="left",padx=(0,18))
        buttons.append(b)
    def worker(t,m):
        nonlocal engine
        try:
            from .predict import Detector
            if engine is None:
                engine=Detector()
            events.put(engine.check(t,m))
        except Exception:
            events.put("Unable to verify or run the local research model.")
    def poll():
        try:
            text=events.get_nowait()
        except Empty:
            root.after(100,poll)
            return
        for w in buttons:
            w.configure(state="normal")
        result.configure(text=text)
    def start():
        t=box.get("1.0","end-1c")
        if not t.strip() or len(t)>32768:
            result.configure(text="Use 1 to 32,768 visible characters.")
            return
        for w in buttons:
            w.configure(state="disabled")
        result.configure(text="Comparing locally…")
        Thread(target=worker,args=(t,mode.get()),daemon=True).start()
        poll()
    def changed(event):
        if box.edit_modified():
            reset()
            box.edit_modified(False)
    box.bind("<<Modified>>",changed)
    buttons.append(box)
    for label,command in (("Compare",start),("Clear",lambda:box.delete("1.0","end"))):
        b=tk.Button(row,text=label,command=command,bg="#125949",fg="white",padx=18,pady=6)
        b.pack(side="left",padx=(0,10))
        buttons.append(b)
    root.mainloop()

if __name__=="__main__":
    main()
