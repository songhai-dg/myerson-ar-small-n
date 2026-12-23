# Numerical sanity checks of the three structural lemmas on random triangle instances (buyer 0 = TRI(inf)).
import numpy as np, mpmath as mp
mp.mp.dps=20
rng=np.random.default_rng(0)
def inst(m):
    v=np.sort(np.exp(rng.uniform(-1.5,2,m)))[::-1]; q=rng.uniform(0.05,0.95,m); return [mp.mpf(x) for x in v],[mp.mpf(x) for x in q]
def AR(r,V,Q,a0=mp.mpf(1)):
    A=[a0]+[V[i]*Q[i]/(1-Q[i]) for i in range(len(V))]
    def act(t,left): return [0]+[i+1 for i in range(len(V)) if (V[i]>t or (left and V[i]==t))]
    def p2(t):
        J=act(t,False); G=mp.fprod([t/(t+A[j]) for j in J]); return 1-G*(1+sum(A[j]/t for j in J))
    J=act(r,True); pm=1-mp.fprod([r/(r+A[j]) for j in J])
    pts=[r]+sorted([x for x in V if x>r])
    I=sum(mp.quad(p2,[pts[k],pts[k+1]]) for k in range(len(pts)-1)) if len(pts)>1 else 0
    return r*pm+I
bad=0
for trial in range(40):
    V,Q=inst(int(rng.integers(1,5)))
    # Lemma A: on each open segment AR is increasing -> sup is at an atom
    edges=[V[-1]*mp.mpf('0.05')]+V[::-1]
    for lo,hi in zip(edges[:-1],edges[1:]):
        xs=[lo+(hi-lo)*mp.mpf(k)/12 for k in range(1,12)]+[hi]
        vals=[AR(x,V,Q) for x in xs]
        if any(vals[i]>vals[i+1]+mp.mpf('1e-14') for i in range(len(vals)-1)): bad+=1
    # recursion: A_{k+1} = A_k - int_{v_{k+1}}^{v_k} D_k + v_{k+1} q_{k+1} G_k(v_{k+1})
    A=[mp.mpf(1)]+[V[i]*Q[i]/(1-Q[i]) for i in range(len(V))]
    for k in range(len(V)-1):
        G=lambda t,k=k: mp.fprod([t/(t+A[j]) for j in range(k+2)])
        D=lambda t,k=k: G(t)*sum(A[j]**2/(t*(t+A[j])) for j in range(k+2))
        lhs=AR(V[k+1],V,Q); rhs=AR(V[k],V,Q)-mp.quad(D,[V[k+1],V[k]])+V[k+1]*Q[k+1]*G(V[k+1])
        if abs(lhs-rhs)>mp.mpf('1e-12'): bad+=1; print("recursion mismatch",lhs,rhs)
    # Lemma C: replacing the last buyer by a deterministic one at v*q keeps its OPT term and does not raise any AR(atom)
    V2=V[:-1]+[V[-1]*Q[-1]]; Q2=Q[:-1]+[mp.mpf(1)-mp.mpf('1e-18')]
    before=max(AR(x,V,Q) for x in V); after=max(AR(x,V2,Q2) for x in V2)
    if after>before+mp.mpf('1e-12'): bad+=1; print("lemma C violated",before,after)
print("violations:",bad)
