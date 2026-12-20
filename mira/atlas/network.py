"""Source-conditioned causal language model and bounded ATLAS scoring."""
import os
os.environ.update(HF_HUB_OFFLINE="1",HF_HUB_DISABLE_TELEMETRY="1",USE_HUB_KERNELS="0")
import torch
from torch import nn
from torch.nn import functional as F
from safetensors.torch import save_file,load_file
from .data import artifact,SOURCES,ensure,CAP,LABELS

K=len(LABELS)


class Adapter(nn.Module):
    def __init__(self,base,rank=16):
        super().__init__()
        self.base=base.requires_grad_(False)
        self.down=nn.Linear(base.in_features,rank,bias=False)
        self.up=nn.Parameter(torch.zeros(K,base.out_features,rank))
        self.drop=nn.Dropout(.05)
        self.source=0

    def forward(self,x):
        z=self.down(self.drop(x.float()))
        update=F.linear(z,self.up[self.source])
        return self.base(x)+(2*update).to(x.dtype)


class Model(nn.Module):
    def __init__(self,device):
        super().__init__()
        from transformers import AutoModelForCausalLM
        self.lm=AutoModelForCausalLM.from_pretrained(artifact(SOURCES[0]),local_files_only=True,
            trust_remote_code=False,use_safetensors=True,dtype=torch.bfloat16 if device=="cuda" else torch.float32,
            attn_implementation="sdpa").requires_grad_(False)
        self.prefix=nn.Parameter(torch.randn(K,self.lm.config.hidden_size)*.02)
        self.adapters=[]
        for layer in self.lm.model.layers:
            for attr in ("q_proj","k_proj","v_proj","o_proj"):
                mod=Adapter(getattr(layer.self_attn,attr))
                setattr(layer.self_attn,attr,mod)
                self.adapters.append(mod)
        ensure(len(self.adapters)==120,"backbone")
        self.to(device)

    def forward(self,ids,source):
        # A single source per microbatch. The prefix predicts the first token.
        for a in self.adapters:
            a.source=source
        x=self.lm.get_input_embeddings()(ids[:,:-1].clamp_min(0))
        p=self.prefix[source].to(x.dtype).view(1,1,-1).expand(len(ids),1,-1)
        hidden=self.lm.model(inputs_embeds=torch.cat((p,x),1),use_cache=False).last_hidden_state
        logits=self.lm.lm_head(hidden)
        return -F.cross_entropy(logits.flatten(0,1).float(),ids.flatten(),ignore_index=-1,
                                reduction="none").view_as(ids)

    def trained(self):
        return {k:p for k,p in self.named_parameters() if p.requires_grad}

    def store(self,path):
        save_file({k:v.detach().cpu().contiguous() for k,v in self.trained().items()},str(path))

    @torch.no_grad()
    def restore(self,path):
        state=load_file(str(path))
        ensure(state.keys()==self.trained().keys(),"adapter keys")
        for k,p in self.trained().items():
            ensure(p.shape==state[k].shape and torch.isfinite(state[k]).all(),"weights")
            p.copy_(state[k])


def batch(seqs,device):
    width=max(1,max(map(len,seqs)))
    ensure(width<=CAP,"token cap")
    return torch.tensor([v+[-1]*(width-len(v)) for v in seqs],device=device,dtype=torch.long)


def aggregate(logp,valid):
    # batch x tokens x candidates, sum only positive competitor advantages
    penalty=(logp.unsqueeze(-2)-logp.unsqueeze(-1)).relu().sum(-1)
    clipped=sum(torch.exp(-penalty/t) for t in (1,2,4,8))/4
    mask=valid.unsqueeze(-1)
    return tuple((a*mask).sum(1)/mask.sum(1).clamp_min(1) for a in (clipped,logp))


@torch.inference_mode()
def score(model,ids):
    return aggregate(torch.stack([model(ids,i) for i in range(K)],-1),ids>=0)
