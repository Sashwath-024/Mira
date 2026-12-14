"""Scratch CNN with explicit valid-window masking, including short strings."""
import torch
from torch import nn
from safetensors.torch import save_file

from mira.storage import staging
from .collect import CFG,LABELS

C=CFG["cnn"]


def encode(strings, width):
    x=torch.zeros((len(strings),width),dtype=torch.long)
    for i,text in enumerate(strings):
        data=list(text.encode()[:width])
        x[i,:len(data)] = torch.tensor(data,dtype=torch.long)+1
    return x


class Network(nn.Module):
    def __init__(self, masked):
        super().__init__()
        self.masked=masked
        self.embedding=nn.Embedding(257,C["embedding"],padding_idx=0)
        self.convs=nn.ModuleList(nn.Conv1d(C["embedding"],C["features"],w) for w in [3,5,7])
        self.out=nn.Sequential(nn.Dropout(C["dropout"]),nn.Linear(3*C["features"],len(LABELS)))

    def forward(self,x):
        lengths=(x!=0).sum(1)
        z=self.embedding(x).transpose(1,2)
        result=[]
        for conv in self.convs:
            a=conv(z).relu()
            if self.masked:
                ends=torch.arange(a.size(-1),device=x.device)+conv.kernel_size[0]
                a=a.masked_fill(ends[None,None,:]>lengths[:,None,None],0.)
            result.append(a.amax(2))
        return self.out(torch.cat(result,dim=1))


def classify(train,test,y,seed,masked,width,path):
    torch.manual_seed(seed)
    net=Network(masked)
    optim=torch.optim.AdamW(net.parameters(),lr=C["lr"])
    x=encode(train,width)
    targets=torch.tensor(y,dtype=torch.long)
    for _ in range(C["epochs"]):
        for batch in torch.randperm(len(y)).split(C["batch"]):
            optim.zero_grad()
            nn.functional.cross_entropy(net(x[batch]),targets[batch]).backward()
            optim.step()
    net.eval()
    with torch.inference_mode():
        predictions=net(encode(test,width)).argmax(1).tolist()
    with staging(path) as temp:
        save_file(net.state_dict(),str(temp))
    return predictions
