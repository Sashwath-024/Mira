"""Local research interface. Answer text exists only in this process."""
import tkinter as tk
from tkinter import messagebox
from tkinter.scrolledtext import ScrolledText
from .predict import Identifier
from .collect import LABELS

INK="#182941"
MUTED="#4c6172"
ACCENT="#056257"
PAPER="#f2f6f7"
WHITE="#ffffff"


class App:
    def __init__(self,root,panel=28):
        self.root=root
        root.title("MIRA   /   Model identification")
        root.configure(bg=PAPER)
        root.minsize(690,580)
        self.panel=panel
        self.engine=Identifier(panel)
        self.answers=[]
        root.columnconfigure(0,weight=1)
        root.rowconfigure(4,weight=1)
        def bar(row,color=PAPER):
            box=tk.Frame(root,bg=color)
            box.grid(row=row,column=0,sticky="nsew",padx=26,pady=6)
            return box
        def label(box,text,size=11,color=INK,bold=False,**kwargs):
            return tk.Label(box,text=text,bg=box["bg"],fg=color,justify="left",
                 font=("Segoe UI",size,"bold" if bold else "normal"),**kwargs)
        def button(box,text,action,primary=False):
            return tk.Button(box,text=text,command=action,font=("Segoe UI",10,"bold"),bd=0,
                  bg=ACCENT if primary else WHITE,fg=WHITE if primary else INK,
                  activebackground="#cfe5df",activeforeground=INK,padx=15,pady=8,cursor="hand2")
        head=bar(0)
        label(head,"MIRA",21,INK,True).pack(side="left")
        label(head,"LOCAL   /   RESEARCH PREVIEW",9,ACCENT,True).pack(side="right")
        guide=bar(1)
        label(guide,"Ask the same model in a fresh chat each time. Copy each question exactly.",11,MUTED,
              wraplength=625).pack(anchor="w")
        row=bar(2)
        self.step=label(row,"",10,ACCENT,True)
        self.step.pack(side="left")
        self.copy=button(row,"Copy question",self.copy_question)
        self.copy.pack(side="right")
        self.question=label(bar(3,WHITE),"",12,wraplength=605,padx=14,pady=12)
        self.question.pack(anchor="w")
        area=bar(4)
        label(area,"Paste the entire answer here",10,INK,True).pack(anchor="w")
        self.answer=ScrolledText(area,height=6,width=65,wrap="word",font=("Segoe UI",11),
                              bg=WHITE,fg=INK,bd=0,padx=12,pady=10,undo=False)
        self.answer.pack(fill="both",expand=True,pady=4)
        controls=bar(5)
        self.submit=button(controls,"Use answer",self.advance,True)
        self.submit.pack(side="right")
        button(controls,"New session",self.reset).pack(side="left")
        button(controls,"Candidates",self.candidates).pack(side="left",padx=8)
        self.result=label(bar(6),"",12,ACCENT,True,wraplength=630)
        self.result.pack(anchor="w")
        label(bar(7),"Uncalibrated ranking of ten local configurations. In a shifted trial 39 of 160 unfamiliar cases received a match. "
              "No answer files or network calls.",10,MUTED,wraplength=630).pack(anchor="w")
        self.show()

    def candidates(self):
        messagebox.showinfo("Candidate configurations","\n".join(LABELS[:10])+
            "\n\nThese labels refer to specific local quantized models. Hosted products are outside this study.")

    def reset(self):
        if (self.answers or self.answer.get("1.0","end-1c")) and not messagebox.askyesno(
                "New session","Clear your answers and switch to a new set of questions?"):
            return
        panel=28+(self.panel-27)%32
        engine=Identifier(panel)
        self.panel,self.engine=panel,engine
        self.answers.clear()
        self.answer.configure(state="normal")
        self.answer.delete("1.0","end")
        self.result.configure(text="")
        self.show()

    def copy_question(self):
        self.root.clipboard_clear()
        self.root.clipboard_append(self.engine.questions[len(self.answers)])
        self.copy.configure(text="Copied")

    def show(self):
        n=len(self.answers)
        done=n==8
        self.step.configure(text=f"SET {self.panel}    /    "+("COMPLETE" if done else f"QUESTION {n+1} OF 8"))
        self.copy.configure(text="Copy question",state="disabled" if done else "normal")
        self.submit.configure(state="disabled" if done else "normal")
        self.question.configure(text="Session complete. Start a new session to try another set." if done
                                 else self.engine.questions[n])
        if done:
            self.answer.configure(state="disabled")
        else:
            self.answer.focus_set()
        if not n:
            self.result.configure(text="The ranking updates after 1, 2, 4 and 8 replies.")

    def advance(self):
        text=self.answer.get("1.0","end-1c")
        if not text.strip() or len(text)>8192:
            messagebox.showinfo("Check answer","Paste a nonempty reply of up to 8,192 characters.")
            return
        answers=self.answers+[text]
        n=len(answers)
        if n in (1,2,4,8):
            result=self.engine.identify(answers)
            message="   ".join(f"{i}. {name}" for i,name in enumerate(result["nearest"],1)) if result["accepted"] else "Insufficient similarity to known models"
            self.result.configure(text=f"After {n}   /   {message}")
        self.answers=answers
        self.answer.delete("1.0","end")
        self.show()


def main():
    root=tk.Tk()
    root.withdraw()
    try:
        App(root)
    except Exception:
        messagebox.showerror("MIRA unavailable","The local study or verified model files could not be loaded.")
        root.destroy()
        return
    root.deiconify()
    root.mainloop()


if __name__=="__main__":
    main()
