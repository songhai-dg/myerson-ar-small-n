# Exact-arithmetic lower-bound certificate. Usage: python3 certificate_exact.py STEP N   (N = number of buyers in triangle_instances.txt)
"""Exact-arithmetic certificate for a lower bound on Gamma = sup OPT/AR.
Instance: buyer 0 = TRI(H, 1/(H+1))  (F0(p)=p/(p+1) below H), buyers 1..m = TRI(v_i,q_i) with rational parameters.
All arithmetic is exact (fractions); the only rounding is upward (ceil) on quantities that enter the upper bound on AR."""
from fractions import Fraction as Fr
import sys, math
def load(path,n):
    rows=[];on=False
    for l in open(path):
        l=l.strip()
        if l.startswith('##'): on=(l.split('=')[1].strip()==str(n)); continue
        if on and l: rows.append(tuple(l.split()))
    return rows
# usage: python3 certificate_exact.py STEP N   (buyer 0 = TRI(inf) is implicit; rows are v_i q_i of the other buyers)
inst=load('triangle_instances.txt',sys.argv[2] if len(sys.argv)>2 else 9)
V=[Fr(a) for a,_ in inst]; Q=[Fr(b) for _,b in inst]; m=len(V)
assert all(V[i]>V[i+1] for i in range(m-1))
A=[Fr(1)]+[V[i]*Q[i]/(1-Q[i]) for i in range(m)]          # F_j(t)=t/(t+a_j) below the atom; a_0=1
S=Fr(0); surv=Fr(1)
for i in range(m): S+=V[i]*Q[i]*surv; surv*=1-Q[i]          # OPT_H = H/(H+1) * (1+S)
STEP=int(sys.argv[1]) if len(sys.argv)>1 else 50000
grid=sorted(set([Fr(k,STEP) for k in range(0,int(V[0]*STEP)+1)]+V))
grid=[t for t in grid if t<=V[0]]
SC=10**18
def ceil_sc(x): return Fr(-((-x.numerator*SC)//x.denominator),SC)   # round up to a multiple of 1e-18
def stats(t):
    """upper bounds on P(max > t) and P(second highest > t) (right-continuous cdfs)"""
    if t==0: return Fr(1),Fr(1)
    prod=Fr(1); s=Fr(0)
    for j in range(m+1):
        if j==0 or t<V[j-1]:
            prod*=t/(t+A[j]); s+=A[j]/t
    return ceil_sc(1-prod), ceil_sc(1-prod*(1+s))
N=len(grid); pm=[None]*N; p2=[None]*N
for k,t in enumerate(grid): pm[k],p2[k]=stats(t)
assert all(p2[k]>=p2[k+1]-Fr(1,SC) for k in range(N-1))   # sanity: monotone
worst=Fr(0); arg=None; suffix=Fr(0)
for k in range(N-2,-1,-1):
    suffix+=p2[k]*(grid[k+1]-grid[k])                      # upper Riemann sum of int_{t_k}^{v_1} P2
    B=grid[k+1]*pm[k]+suffix                               # >= AR(r) for every r in (t_k, t_{k+1}]  (and r=0 when k=0)
    if B>worst: worst=B; arg=(grid[k],grid[k+1])
# r > v_1: only buyer 0 can reach the reserve: AR(r) = r/(r+1) < 1 for r<H, and H/(H+1) at r=H.
ARbound=max(worst,Fr(1))
lb=(1+S)/ARbound
print("grid points:",N)
print("1+S (limit of OPT as H->inf) =",float(1+S))
print("sup_r AR <=",float(ARbound),"attained bound on interval",(float(arg[0]),float(arg[1])))
print("certified: Gamma >=",math.floor(float(lb)*1e6)/1e6)
