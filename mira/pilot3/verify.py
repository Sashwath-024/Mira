"""Bounded static parsing and deterministic grading, no execution of model output."""
import ast
import json
import re
from dataclasses import dataclass
from mira.pilot2.audit import clean

FLAGS=("parsed","correct","compliant","valid","low","high","off_one","decoy","copied_input","unparsed")
STRUCT=("syntax","signature","loop","while","comprehension","if","return","lambda","import","call",
        "assignment","builtin","append","dict","docstring","fenced","annotated")
TRANSITIONS=("changed","both_correct","repair","regression","new_format","lost_format","stable_error")


@dataclass
class Grade:
    answer: object
    flags: tuple
    shape: tuple

    @property
    def success(self):
        return self.flags[3]


def structure(text):
    fenced=text.startswith("```")
    block=re.fullmatch(r"```(?:python|py)?\s*(.*?)\s*```",text,flags=re.I|re.S)
    source=block[1] if block else text
    try:
        if len(source)>8192:
            raise ValueError("static length limit")
        root=ast.parse(source)
    except (ValueError,SyntaxError,RecursionError,OverflowError):
        return (0,)*15+(int(fenced),0)
    defs=[f for f in root.body if isinstance(f,ast.FunctionDef) and f.name=="solve"]
    func=defs[0] if len(defs)==1 else None
    signature=bool(func and [a.arg for a in func.args.args]==["xs"] and not (
        func.args.posonlyargs or func.args.kwonlyargs or func.args.vararg or func.args.kwarg))
    nodes=list(ast.walk(func if func else root))
    def has(*classes):
        return any(isinstance(t,classes) for t in nodes)
    names={n.id for n in nodes if isinstance(n,ast.Name)}
    return tuple(map(int,[True,signature,has(ast.For),has(ast.While),
        has(ast.ListComp,ast.SetComp,ast.DictComp,ast.GeneratorExp),has(ast.If,ast.IfExp),
        has(ast.Return),has(ast.Lambda),has(ast.Import,ast.ImportFrom),has(ast.Call),
        has(ast.Assign,ast.AnnAssign,ast.AugAssign),bool(names&{"sum","max","any","all","min","sorted"}),
        any(isinstance(n,ast.Attribute) and n.attr=="append" for n in nodes),
        has(ast.Dict,ast.DictComp) or "dict" in names,bool(func and ast.get_docstring(func)),fenced,
        bool(func and (func.returns or any(a.annotation for a in func.args.args)))]))


def grade(task,v,text):
    text=text.strip()
    target=task["targets"][v]
    num=None
    shape=(0,)*len(STRUCT)
    if task["mode"]=="code":
        shape=structure(text)
        parsed,correct=shape[:2]
        compliant=bool(parsed and not shape[15] and (not v or shape[2]))
        answer=None
    elif task["mode"]=="logic":
        words=re.findall(r"\b(?:YES|NO)\b",text.upper())
        answer=words[0] if len(set(words))==1 else None
        compliant=text in ("YES","NO")
        parsed=answer is not None
        correct=answer==target
    else:
        # Unique signed integer, no fractional, exponent or thousands syntax.
        matches=re.findall(r"(?<![\w.,+-])[+-]?\d+(?!\w|[.,]\d)",text)
        if len(matches)==1 and len(matches[0])<16:
            num=int(matches[0])
        compliant=bool(re.fullmatch(r"[+-]?\d+",text))
        if task["mode"]=="format" and v:
            try:
                obj=json.loads(text,object_pairs_hook=lambda pairs:pairs)
                compliant=bool(text.startswith("{") and isinstance(obj,list) and len(obj)==1
                               and obj[0][0]=="answer" and type(obj[0][1]) is int)
                if compliant:
                    num=obj[0][1]
            except (ValueError,RecursionError,IndexError,TypeError):
                compliant=False
        answer=num
        parsed=num is not None
        correct=num==target
    numeric=num is not None
    supplied={int(n) for n in re.findall(r"\d+",task["prompts"][v])}
    flags=(parsed,correct,compliant,correct and compliant,numeric and num<target,
           numeric and num>target,numeric and abs(num-target)==1,numeric and num==task.get("decoy"),
           numeric and not correct and num in supplied,not parsed)
    return Grade(answer,tuple(map(int,flags)),shape)


def transitions(a,b):
    f,g=a.flags,b.flags
    both=a.answer is not None and b.answer is not None
    return tuple(map(int,[both and a.answer!=b.answer,f[1] and g[1],not f[1] and g[1],
                     f[1] and not g[1],not f[2] and g[2],f[2] and not g[2],
                     both and a.answer==b.answer and not f[1] and not g[1]]))
