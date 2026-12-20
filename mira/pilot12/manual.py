"""Personal offline comparison only. No account access, storage or fitting."""
import tkinter as tk
from tkinter import messagebox
from tkinter.scrolledtext import ScrolledText
import re
import numpy as np
from .evaluate import MASK,compare,scores,model

APPS=("ChatGPT","Claude","Gemini")
PROMPT="List five different associations for the word nostalgia. Reply with five lowercase words separated by commas, without explanation."
MARKERS=re.compile(r"(?i)\b(?:openai|chatgpt|claude|anthropic|google|gemini|gpt|sonnet|opus|haiku|flash)\b")


def clean(t):
    if type(t) is not str or not t.strip() or len(t)>4096 or re.search(r"<\||\|>|</?(think|analysis)>",t,re.I):
        raise ValueError("Paste only the visible reply, up to 4,096 characters.")
    return MARKERS.sub("[redacted]",MASK.sub("[redacted]",t))


def match(weights,bank,anonymous):
    refs=np.array([[clean(a) for a in pair] for pair in bank],object)
    if refs.shape!=(3,2):
        raise ValueError("Six reference answers are required.")
    x=compare(refs,[clean(anonymous)],dict(kind="generic",answer=None))
    v=scores(x,weights)[0]
    return None if np.isclose(v,v.max(),rtol=0,atol=1e-10).sum()!=1 else int(v.argmax())


class Demo:
    def __init__(self,root):
        self.root=root
        self.w=model()
        root.title("MIRA 12   /   Personal comparison")
        root.configure(bg="#f4f7f5")
        root.minsize(655,535)
        self.entries=[]
        def label(text,size=11,bold=False):
            t=tk.Label(root,text=text,bg="#f4f7f5",fg="#193c42",font=("Segoe UI",size,"bold" if bold else "normal"),
                       wraplength=610,justify="left",anchor="w")
            t.pack(fill="x",padx=24,pady=6)
            return t
        label("MIRA   /   Compare three apps",18,True)
        label("Personal demonstration only. Use permitted replies from separate fresh chats. Keep each app's model setting unchanged. No sign-in, network calls or saving by MIRA.",10)
        self.step=label("",12,True)
        label(PROMPT,12)
        box=tk.Frame(root,bg="#f4f7f5")
        box.pack(fill="x",padx=24,pady=4)
        def button(parent,text,cmd):
            x=tk.Button(parent,text=text,command=cmd,font=("Segoe UI",10,"bold"),bg="#006859",fg="white",padx=12,pady=7,bd=0)
            x.pack(side="left",padx=(0,10))
            return x
        button(box,"Copy question",self.copy)
        button(box,"Clear session",self.clear)
        self.text=ScrolledText(root,height=4,width=62,font=("Segoe UI",11),wrap="word",undo=False)
        self.text.pack(fill="both",expand=True,padx=24,pady=8)
        self.actions=tk.Frame(root,bg="#f4f7f5")
        self.actions.pack(fill="x",padx=24,pady=4)
        self.next=button(self.actions,"Use reply",self.add)
        self.feedback=label("",11,True)
        label("Nine fresh chats in total. One trial cannot verify model identity. The tool must pick among three apps unless tied. Never paste passwords or account details.",10)
        self.show()

    def copy(self):
        self.root.clipboard_clear()
        self.root.clipboard_append(PROMPT)

    def clear(self):
        if self.entries and not messagebox.askyesno("Reset","Discard the current comparison?"):
            return
        self.entries=[]
        self.text.configure(state="normal")
        self.text.delete("1.0","end")
        self.next.configure(state="normal")
        self.feedback.configure(text="")
        self.show()

    def show(self):
        i=len(self.entries)
        if i==9:
            self.step.configure(text="Complete. Select Clear session to repeat.")
            self.next.configure(state="disabled")
            self.text.configure(state="disabled")
        else:
            phase=("Reference 1","Reference 2","Test")[i//3]
            self.step.configure(text=f"{i+1} of 9   /   {phase}   /   Paste a fresh {APPS[i%3]} reply")
            self.text.focus_set()

    def add(self):
        t=self.text.get("1.0","end-1c")
        try:
            value=clean(t)
        except ValueError as e:
            self.feedback.configure(text=str(e))
            return
        self.entries.append(value)
        self.text.delete("1.0","end")
        self.feedback.configure(text="")
        if len(self.entries)==9:
            refs=list(zip(self.entries[:3],self.entries[3:6]))
            guesses=[match(self.w,refs,q) for q in self.entries[6:]]
            outcomes=[APPS[i]+" → "+("tie" if j is None else APPS[j]) for i,j in enumerate(guesses)]
            self.feedback.configure(text=f"{sum(i==j for i,j in enumerate(guesses))} of 3 matched.  "+"   ·   ".join(outcomes))
            self.entries=[None]*9
        self.show()


if __name__=="__main__":
    root=tk.Tk()
    root.withdraw()
    try:
        Demo(root)
    except Exception:
        messagebox.showerror("MIRA unavailable","Could not verify the local classifier.")
        root.destroy()
    else:
        root.deiconify()
        root.mainloop()
