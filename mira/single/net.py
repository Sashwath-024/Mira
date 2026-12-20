"""Fixed scratch byte network. Train only on paired fit rows."""
import torch,time
from torch import nn
import numpy as np
from safetensors.torch import load_file,save_file
from .data import dataset,BASE,ROOT,direct,digest,save,file,ensure

SEEDS=(17,43,91)


def tensor(texts):
    a=np.zeros((len(texts),512),np.int16)
    for i,t in enumerate(texts):
        v=t.encode()
        if len(v)>512:
            v=v[:256]+v[-256:]
        a[i,:len(v)]=np.frombuffer(v,dtype=np.uint8).astype(np.int16)+1
    return torch.from_numpy(a).long()


class ByteCNN(nn.Module):
    def __init__(self):
        super().__init__()
        self.embed=nn.Embedding(257,24,padding_idx=0)
        self.layers=nn.Sequential(nn.Conv1d(24,48,5,padding=2),nn.GELU(),nn.MaxPool1d(2),
                                  nn.Conv1d(48,64,5,padding=2),nn.GELU(),nn.MaxPool1d(2),
                                  nn.Conv1d(64,64,3,padding=1),nn.GELU())
        self.head=nn.Sequential(nn.Dropout(.15),nn.Linear(128,4))

    def forward(self,x):
        a=self.layers(self.embed(x).transpose(1,2))
        return self.head(torch.cat([a.amax(2),a.mean(2)],1))


def predict(net,x):
    net.eval()
    with torch.inference_mode():
        return torch.cat([net(a) for a in x.split(128)]).numpy()


def main():
    torch.set_num_threads(3)
    torch.use_deterministic_algorithms(True)
    x,y,s,_,_=dataset()
    train=np.where((s=="fit")&(x!=""))[0]
    inputs=tensor(x)
    target=torch.from_numpy(y).long()
    folder=direct(ROOT/"runs"/f"single-cnn-{time.time_ns()}")
    folder.mkdir()
    hashes={}
    print(folder.name,flush=True)
    for seed in SEEDS:
        torch.manual_seed(seed)
        net=ByteCNN()
        optimizer=torch.optim.AdamW(net.parameters(),lr=.002)
        for epoch in range(5):
            order=np.random.default_rng(seed*100+epoch).permutation(train)
            for start in range(0,len(order),96):
                ix=order[start:start+96]
                loss=nn.functional.cross_entropy(net(inputs[ix]),target[ix])
                optimizer.zero_grad()
                loss.backward()
                optimizer.step()
            print(seed,epoch+1,flush=True)
        name=f"byte-{seed}.safetensors"
        path=folder/name
        save_file(net.state_dict(),str(path))
        hashes[name]=digest(path)
        copy=ByteCNN()
        copy.load_state_dict(load_file(str(path)))
        np.testing.assert_allclose(predict(net,inputs[:128]),predict(copy,inputs[:128]))
    save(folder/"receipt.json",dict(files=hashes,data=digest(ROOT/"reports/single-data.json"),code=digest(__file__)))
    save(BASE/"network.json",dict(run=folder.name,receipt=digest(folder/"receipt.json")))


if __name__=="__main__":
    main()
