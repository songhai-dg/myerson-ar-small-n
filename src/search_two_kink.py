# Usage: python3 search_two_kink.py M SEED TRIALS   (M = buyers other than the top one)
# Beyond triangles: each buyer has a concave piecewise-linear revenue curve with TWO kinks ("quadrilateral"), still regular.
# Buyer i: atom q0 at top value v; middle segment with virtual value beta in [tri-slope, v]; tail segment down to (1,0).
# w=0 reproduces TRI(v,q0). Buyer 0 is TRI(inf) as before. Test: can w>0 push OPT/AR above the triangle optimum 2.16364?
import os, sys, numpy as np
from scipy.optimize import minimize
gx,gw=np.polynomial.legendre.leggauss(6); M=14
sig=lambda z:1/(1+np.exp(-z))
def unpack(x):
    n=len(x)//4; v=np.exp(x[:n]); q0=np.clip(sig(x[n:2*n]),1e-9,1-1e-9); s=np.clip(sig(x[2*n:3*n]),1e-6,1-1e-6); w=np.clip(sig(x[3*n:]),0,1-1e-9)
    q1=q0+(1-q0)*s; tri=-v*q0/(1-q0); beta=tri+w*(v-tri); R1=v*q0+beta*(q1-q0); p1=R1/q1; alpha=v*q0-beta*q0; gam=R1/(1-q1)
    return v,q0,q1,beta,R1,p1,alpha,gam
def Fm(t,P,left=False):
    v,q0,q1,beta,R1,p1,alpha,gam=P; t=np.asarray(t)[:,None]
    mid=1-alpha/np.maximum(t-beta,1e-300)          # p1 <= t < v
    low=t/(t+gam)                                  # t < p1
    f=np.where(t<p1,low,mid)
    return np.where((t>v)|((t==v)&(not left)),1.0,np.clip(f,0,1))
def opt(P):
    v,q0,q1,beta,R1,p1,alpha,gam=P
    vals=np.concatenate([v,np.maximum(beta,0)]); order=np.argsort(-vals)
    # P(phi_i < x) for thresholds x: E[max^+] = sum over sorted distinct values of x*(P(max>=x)-P(max>x)); use integral form
    xs=vals[order]; tot=0.0; prev_cdf=None
    def cdf_lt(x):  # P(all phi_i < x), strict
        pi=np.where(v<x,1.0,np.where(np.maximum(beta,0)<x,1-q0,1-q1)); pi=np.where((beta<=0)&(v>=x),1-q0,pi); return np.prod(pi)
    # E[max^+] = int_0^inf P(max >= x) dx = sum over intervals between sorted values
    pts=np.concatenate([[0.0],np.sort(np.unique(vals[vals>0]))])
    for a,b in zip(pts[:-1],pts[1:]): tot+=(b-a)*(1-cdf_lt(b))
    return 1+tot           # buyer 0 (TRI(inf)) sits above everyone and adds exactly 1 in the limit
def ar_all(P):
    v,q0,q1,beta,R1,p1,alpha,gam=P
    bp=np.sort(np.unique(np.concatenate([v,p1,[min(p1.min(),v.min())*1e-3]]))); fr=(np.arange(1,M+1)/(M+1))
    r=np.sort(np.concatenate([a*(b/a)**fr for a,b in zip(bp[:-1],bp[1:]) if b>a*(1+1e-12)]+[bp[1:]]))
    lo=r[:-1]; hi=r[1:]; mid=(lo+hi)/2; half=(hi-lo)/2; t=(mid[:,None]+half[:,None]*gx[None,:]).ravel()
    f=np.clip(Fm(t,P),1e-300,1); f=np.concatenate([(t/(t+1))[:,None],f],axis=1); pr=np.prod(f,axis=1)
    p2=np.clip(1-pr-pr*np.sum((1-f)/f,axis=1),0,1)
    seg=(p2.reshape(-1,len(gx))*gw).sum(1)*half; I=np.concatenate([np.cumsum(seg[::-1])[::-1],[0.0]])
    fl=Fm(r,P,left=True); return r*(1-np.prod(fl,axis=1)*(r/(r+1)))+I
def run(x0):
    cons={'type':'ineq','fun':lambda x:1-ar_all(unpack(x))}
    res=minimize(lambda x:-opt(unpack(x)),x0,method='SLSQP',constraints=[cons],options={'maxiter':500,'ftol':1e-13})
    P=unpack(res.x); return res.x,opt(P),ar_all(P).max()
if __name__=='__main__':
    n=int(sys.argv[1]); rng=np.random.default_rng(int(sys.argv[2])); ntr=int(sys.argv[3])
    tri=[l.split() for l in open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'start_n9.txt'))][1:1+n]; v=np.array([float(a) for a,b in tri]); q=np.clip(np.array([float(b) for a,b in tri]),1e-6,1-1e-4)
    lg=lambda p:np.log(p/(1-p)); best=None
    for trial in range(ntr):
        if trial==0: x0=np.concatenate([np.log(v),lg(q),np.zeros(n),np.full(n,-12.0)])       # exact triangle optimum (w ~ 0)
        else:
            x0=np.concatenate([np.log(v)+0.1*rng.normal(size=n),lg(q)+0.3*rng.normal(size=n),rng.normal(size=n),rng.uniform(-4,1,n)])
        try:
            x,o,a=run(x0)
            for _ in range(2): x,o,a=run(x+1e-3*rng.normal(size=4*n))
        except Exception as e: print("fail",e); continue
        P=unpack(x); wv=(P[3]-(-P[0]*P[1]/(1-P[1])))/(P[0]+P[0]*P[1]/(1-P[1]))
        val=o/max(a,1.0); print(f"n={n} trial {trial}: ratio={val:.6f}  max w={wv.max():.4f}  w={np.round(wv,3)}",flush=True)
