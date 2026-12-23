# Numerical check of the bound used for the midpoint-rule remainder in branch_and_bound.c:
#   f(t) = P[second highest > t] for buyers F_j(t) = t/(t+a_j), j = 0..K-1 (a_0 = 1)
#   claim: f''(t) >= -K(K-1) / (16 t^2)
# Proved as Lemma E in PROOF.md; this script is an independent check of the bound and of the identity in the proof.
import mpmath as mp, random
mp.mp.dps = 30; random.seed(1); worst = 0; err = 0
for trial in range(3000):
    K = random.randint(2, 7); a = [mp.mpf(1)] + [mp.mpf(10)**random.uniform(-4, 4) for _ in range(K-1)]
    f = lambda t: 1 - mp.fprod([t/(t+x) for x in a]) * (1 + sum(x/t for x in a))
    t = mp.mpf(10)**random.uniform(-4, 4)
    r = mp.diff(f, t, 2) * t * t / (K*(K-1)/mp.mpf(16))
    worst = min(worst, r)
    # identity used in the proof of Lemma E
    u = [x/(t+x) for x in a]; g = [x*(1-x) for x in u]
    P0 = lambda S: mp.fprod([1-u[k] for k in S]); P1 = lambda S: P0(S)*mp.fsum([u[k]/(1-u[k]) for k in S])
    R = lambda *d: [k for k in range(K) if k not in d]
    rhs = mp.fsum([g[j]*(2-2*u[j])*P1(R(j)) for j in range(K)]) + mp.fsum([g[i]*g[j]*(P0(R(i,j))-P1(R(i,j))) for i in range(K) for j in range(K) if i != j])
    err = max(err, abs(mp.diff(f, t, 2)*t*t - rhs))
print("min over samples of f''(t) t^2 / (K(K-1)/16):", mp.nstr(worst, 8), " (the bound holds iff this is >= -1)")
print("max |t^2 f'' - identity of Lemma E|:", mp.nstr(err, 3))
