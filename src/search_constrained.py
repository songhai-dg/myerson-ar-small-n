# Usage: python3 search_constrained.py M SEED TRIALS   (M = buyers other than the top one, so n = M + 1); writes c<M>_<SEED>.txt
# Floating-point search only: it suggests instances, it certifies nothing. Certify with certificate_exact.py.
# Constrained formulation: buyer 0 = TRI(inf) (F0(p)=p/(p+1)); others TRI(v_i,q_i).
# maximize OPT = 1 + sum_{v desc} v_i q_i prod_{earlier}(1-q_j)   s.t.  AR_r <= 1 for all reserves r.
import sys, numpy as np
from scipy.optimize import minimize
gx,gw=np.polynomial.legendre.leggauss(6)
M=14   # interior candidate reserves per segment
def unpack(x):
    n=len(x)//2; v=np.exp(x[:n]); q=1/(1+np.exp(-x[n:])); q=np.clip(q,1e-12,1-1e-12); return v,q
def Fmat(t,v,q,left=False):
    t=np.asarray(t)[:,None]
    f=t*(1-q)/(t*(1-q)+v*q)
    f=np.where((t>v) | ((t==v)&(not left)),1.0,f)
    return f
def P2(t,v,q):
    f=np.clip(Fmat(t,v,q),1e-300,1); f0=(t/(t+1))[:,None]
    f=np.concatenate([f0,f],axis=1)
    pr=np.prod(f,axis=1); s=np.sum((1-f)/f,axis=1)
    return np.clip(1-pr-pr*s,0,1)
def opt(v,q):
    o=np.argsort(-v); surv=np.concatenate([[1.0],np.cumprod(1-q[o])[:-1]]); return 1+np.sum(v[o]*q[o]*surv)
def ar_all(v,q):
    """AR at candidate reserves: atoms (left-limit) and interior points of every segment; returns array."""
    bp=np.sort(np.unique(np.concatenate([v,[np.min(v)*1e-3]])))   # ascending edges
    fr=(np.arange(1,M+1)/(M+1))
    cands=[]
    for a,b in zip(bp[:-1],bp[1:]): cands.append(a*(b/a)**fr)
    r=np.sort(np.concatenate(cands+[bp[1:]]))
    # integral of P2 from r_k to vmax: integrate between consecutive points
    lo=r[:-1]; hi=r[1:]; mid=(lo+hi)/2; half=(hi-lo)/2
    t=(mid[:,None]+half[:,None]*gx[None,:]).ravel()
    seg=(P2(t,v,q).reshape(-1,len(gx))*gw).sum(1)*half
    I=np.concatenate([np.cumsum(seg[::-1])[::-1],[0.0]])
    fl=Fmat(r,v,q,left=True); pm=1-np.prod(fl,axis=1)*(r/(r+1))
    return r*pm+I
def run(x0,iters=400):
    cons={'type':'ineq','fun':lambda x:1-ar_all(*unpack(x))}
    res=minimize(lambda x:-opt(*unpack(x)),x0,method='SLSQP',constraints=[cons],options={'maxiter':iters,'ftol':1e-12})
    v,q=unpack(res.x); return res.x,opt(v,q),ar_all(v,q).max()
if __name__=='__main__':
    n=int(sys.argv[1]); seed=int(sys.argv[2]); rng=np.random.default_rng(seed)
    base=np.array([[1.8512,0.2918],[0.9700,0.6138],[0.7231,0.99999]])
    best=None
    for trial in range(int(sys.argv[3])):
        if trial%2==0:
            vq=[tuple(b) for b in base]
            while len(vq)<n: vq.append((np.exp(rng.uniform(-1.2,1.6)),np.exp(rng.uniform(-6,-1))))
            vq=np.array(vq[:n])
        else:
            vq=np.column_stack([np.exp(rng.uniform(-1.2,1.8,n)),rng.uniform(0.02,0.9,n)]); vq[0,1]=0.999
        x0=np.concatenate([np.log(vq[:,0]),np.log(vq[:,1]/(1-vq[:,1]))])+0.05*rng.normal(size=2*n)
        try:
            x,o,a=run(x0)
            for _ in range(3): x,o,a=run(x+1e-3*rng.normal(size=2*n))
        except Exception as e: continue
        val=o/max(a,1.0)
        if best is None or val>best[0]: best=(val,x,o,a); print(f"n={n} trial {trial}: OPT={o:.6f} maxAR={a:.6f} ratio={val:.6f}",flush=True)
    v,q=unpack(best[1]); o=np.argsort(-v)
    with open(f"c{n}_{seed}.txt","w") as f:
        f.write("1e12 1e-12\n"); [f.write(f"{v[i]:.15g} {q[i]:.15g}\n") for i in o]
