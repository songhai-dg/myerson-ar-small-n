# Numerical check of the bound used for the midpoint-rule remainder in branch_and_bound.c:
#   f(t) = P[second highest > t] for buyers F_j(t) = t/(t+a_j), j = 0..K-1 (a_0 = 1)
#   claim: f''(t) >= -K(K-1) / (16 t^2)
# This is checked numerically here; it is NOT proved in PROOF.md.
import mpmath as mp, random
mp.mp.dps = 30; random.seed(1); worst = 0
for trial in range(3000):
    K = random.randint(2, 7); a = [mp.mpf(1)] + [mp.mpf(10)**random.uniform(-4, 4) for _ in range(K-1)]
    f = lambda t: 1 - mp.fprod([t/(t+x) for x in a]) * (1 + sum(x/t for x in a))
    t = mp.mpf(10)**random.uniform(-4, 4)
    r = mp.diff(f, t, 2) * t * t / (K*(K-1)/mp.mpf(16))
    worst = min(worst, r)
print("min over samples of f''(t) t^2 / (K(K-1)/16):", mp.nstr(worst, 8), " (the bound holds iff this is >= -1)")
