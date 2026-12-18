"""Optional eight-answer review mode, independent of the original launch path."""
import tkinter as tk
from tkinter import messagebox
import numpy as np
from threadpoolctl import threadpool_limits
from mira.pilot8.desktop import App
from mira.pilot8.model import infer
from .evaluate import MASK,ROOT,file


def review(engine,answers):
    if len(answers)!=8:
        return "Complete all eight questions for the second check."
    q=np.array([[[MASK.sub("[redacted]",s) for s in answers]]],dtype=object)
    with threadpool_limits(limits=1):
        z,sim,count=infer(engine.model,([engine.panel],engine.bank[None],q))[8]
    threshold=file(ROOT/"reports/pilot9.json")["budgets"]["8"]["verifier"]["cut"]
    if sim[0,0]<0 or z["full"].max()/8<threshold:
        return "Second check declined a match. Treat the source as unknown."
    return "Second check passed. An unfamiliar model can still pass."


class ReviewApp(App):
    def advance(self):
        super().advance()
        if len(self.answers)==8:
            note=review(self.engine,self.answers)
            if not self.engine.identify(self.answers)["accepted"]:
                note="Original check declined a match. Treat the source as unknown."
            messagebox.showinfo("MIRA 9  /  Experimental review",note+"\n\nThe original ranking is unchanged. The second check can reject genuine models.")


if __name__=="__main__":
    root=tk.Tk()
    root.withdraw()
    try:
        ReviewApp(root)
        root.title("MIRA 9   /   Experimental review after eight replies")
    except Exception:
        messagebox.showerror("MIRA unavailable","Unable to load the verified local model.")
        root.destroy()
    else:
        root.deiconify()
        root.mainloop()
