"""Panel-restricted version loss, unrestricted 20-way predictions."""
from . import transfer949 as r, agent950 as ag
from .screen954 import evaluate
from .transfer949 import net,ev,np,ex,threadpool_limits,ensure
ART=ex.RUN/"conditional954.npz"

def train(parts):
    a,x=parts["train"]
    b,t=parts["team_train"]
    use=ev.known(b)
    panel=np.concatenate([np.where(a[:,3]=="historical",a[:,1],"research"),b[use,1]])
    y=np.concatenate([ev.targets(a),ev.targets(b[use])])
    ensure(all(len(set(y[panel==k]))>1 for k in np.unique(panel)),"panel support")
    print(len(y),[(k,len(set(y[panel==k]))) for k in np.unique(panel)],flush=True)
    return net.train(np.vstack([x,t[use]]),y,ev.weights(y,panel),panel=panel)

def main():
    parts=r.inputs()
    p=train(parts)
    ag.persist(ART,**p)
    evaluate(parts,p)

if __name__=="__main__":
    net.torch.set_num_threads(1)
    with threadpool_limits(1):main()
