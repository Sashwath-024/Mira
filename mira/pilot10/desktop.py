"""Private MIRA preview, stateless between sessions."""
import tkinter as tk
from tkinter import messagebox
from tkinter.scrolledtext import ScrolledText
from .quick import Quick

INK="#142943"
BG="#f3f6fa"
ACCENT="#006659"


class App:
    def __init__(self,root):
        self.root=root
        root.title("MIRA 10    /    Model identification")
        root.geometry("780x680")
        root.minsize(710,610)
        root.configure(bg=BG)
        self.answers=[]
        self.engine=None
        def line():
            frame=tk.Frame(root,bg=BG)
            frame.pack(fill="x",padx=26,pady=6)
            return frame
        def label(box,text,size=11,color=INK,bold=False):
            x=tk.Label(box,text=text,bg=BG,fg=color,justify="left",anchor="w",wraplength=645,
                       font=("Segoe UI",size,"bold" if bold else "normal"))
            x.pack(side="left")
            return x
        def button(box,text,action,primary=False):
            b=tk.Button(box,text=text,command=action,bd=0,padx=13,pady=8,cursor="hand2",
                    fg="white" if primary else INK,bg=ACCENT if primary else "white",font=("Segoe UI",10,"bold"))
            b.pack(side="left",padx=(0,6))
            return b
        label(line(),"MIRA    /    10",20,INK,True)
        menu=line()
        button(menu,"Ten models",lambda:self.start(False))
        button(menu,"Expanded lab",lambda:self.start(True))
        button(menu,"New questions",lambda:self.start(self.engine.expanded,True))
        button(menu,"Candidates",self.candidates)
        self.info=label(line(),"",10,ACCENT,True)
        label(line(),"Use one model. Start a fresh chat for each question, then paste its full reply.",11)
        row=line()
        button(row,"Copy question",self.copy)
        self.step=label(row,"",11,ACCENT,True)
        self.question=label(line(),"",12)
        self.text=ScrolledText(root,wrap="word",height=6,bd=0,padx=12,pady=12,font=("Segoe UI",11))
        self.text.pack(fill="both",expand=True,padx=26,pady=6)
        self.submit=button(line(),"Use reply",self.advance,True)
        self.output=label(line(),"",12,INK,True)
        label(line(),"Research only. Local checkpoints, no hosted products. Rankings are uncalibrated. Pasted replies stay in memory.",10)
        self.start(False)

    def start(self,expanded,new=False):
        if (self.answers or self.text.get("1.0","end-1c")) and not messagebox.askyesno("Start over","Clear these replies?"):
            return
        panel=28
        if new:
            panel+=(self.engine.panel-27)%(16 if expanded else 32)
        try:
            self.engine=Quick(panel,expanded)
        except Exception:
            messagebox.showerror("MIRA","Could not verify the local model files for this mode.")
            return
        self.answers=[]
        self.text.configure(state="normal")
        self.text.delete("1.0","end")
        self.output.configure(text="Enter four replies to see the first ranking.")
        self.info.configure(text="EXPANDED LAB    /    12 local models including gpt-oss-20b and Qwen3.5-4B. Always picks a candidate, even for unknowns." if expanded else
                            "TEN MODELS    /    Four replies missed over half the unfamiliar cases. Continue to eight before relying on a shortlist.")
        self.show()

    def candidates(self):
        if self.engine:
            messagebox.showinfo("Local configurations","\n".join(self.engine.labels)+
                ("\n\nOSS20B = OpenAI gpt-oss-20b (MXFP4)\nQwen35-4B = Qwen3.5-4B (Q4_K_M)" if self.engine.expanded else ""))

    def copy(self):
        if self.engine and len(self.answers)<len(self.engine.order):
            self.root.clipboard_clear()
            self.root.clipboard_append(self.engine.questions[len(self.answers)])
            self.step.configure(text=self.step.cget("text").split("    ·    ")[0]+"    ·    Copied")

    def show(self):
        n=len(self.answers)
        done=n==len(self.engine.order)
        self.step.configure(text=f"Set {self.engine.panel}    /    "+("Complete" if done else f"Question {n+1} of {len(self.engine.order)}"))
        self.question.configure(text="Session complete. Choose New questions to try another set." if done else self.engine.questions[n])
        self.submit.configure(state="disabled" if done else "normal")
        if done:
            self.text.configure(state="disabled")
        else:
            self.text.focus_set()

    def advance(self):
        t=self.text.get("1.0","end-1c")
        if not t.strip() or len(t)>8192:
            messagebox.showinfo("Check reply","Paste one nonempty reply, up to 8,192 characters.")
            return
        self.answers.append(t)
        self.text.delete("1.0","end")
        n=len(self.answers)
        if n in (4,8):
            names=self.engine.identify(self.answers)
            title="Forced ranking" if self.engine.expanded else ("Preview" if n==4 else "Eight replies")
            result="   ".join(f"{j}. {s}" for j,s in enumerate(names,1)) or "Insufficient evidence for a match"
            self.output.configure(text=title+"    /    "+result)
        self.show()


if __name__=="__main__":
    root=tk.Tk()
    App(root)
    root.mainloop()
