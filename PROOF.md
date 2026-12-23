# Upper bounds on OPT/AR for triangular instances with 3 and 4 buyers

CUFE Institute for AI & Digital Finance (CUFE AI²F), Central University of Finance and Economics. AI-assisted; see `docs/AI_ASSISTED_WORKFLOW.md`.

## Setting

One item, independent buyers with regular value distributions. OPT is the revenue of Myerson's optimal auction; AR is the revenue of the second-price auction with the best anonymous reserve. The worst-case ratio Γ = sup OPT/AR is known to lie between about 2.1636 and C* ≈ 2.6202.

A triangular distribution TRI(v, q) has an atom of mass q at v and, below v,

    F(p) = p / (p + a),   a = v q / (1 − q),   0 ≤ p < v.

TRI(∞) denotes the equal-revenue distribution F(p) = p/(p+1). TRI(v, 1) is the point mass at v.

Let Γ_n be the supremum of OPT/AR over instances of n buyers, all triangular.

## Results

| n | lower bound on Γ_n | upper bound on Γ_n | source of the lower bound |
|---|---|---|---|
| 2 | 2 | 2 | classical |
| 3 | 2.136076 | 2.13608 | 3-buyer instance of Jin, Lu, Tang, Xiao (SICOMP 2020) |
| 4 | 2.159604 | 2.15970 | 4-buyer instance of Jin, Lu, Tang, Xiao (SICOMP 2020) |

The lower bounds are certified with exact rational arithmetic (`src/certificate_exact.py`). The upper bounds for n = 3, 4 are new as far as we could find; they are computer-assisted (`src/branch_and_bound.c`) and rely on Lemmas B–D below.

Consequence: within triangular instances, the 3- and 4-buyer instances of Jin et al. are optimal up to 10^-4, and any triangular instance with ratio above 2.1597 needs at least 5 buyers. Ratios of about 2.1636 are reached with 5 or more buyers (see `mithril-logic/anonymous-reserve-gap`).

## Structural lemmas

Order buyers 0, 1, …, m by v, decreasing. Write a_j for the parameter of buyer j, G_k(t) = Π_{j≤k} t/(t+a_j) and A_k = AR(v_k).

**Lemma A (best reserve at an atom).** On each interval (v_{k+1}, v_k), AR(r) is strictly increasing:

    d/dr AR(r) = G_k(r) · Σ_{j≤k} a_j² / (r (r + a_j)) > 0.

So sup_r AR(r) = max_k A_k (and the limit r → ∞). This is Lemma 9 of Jin, Lu, Tang, Xiao. It gives the recursion

    A_{k+1} = A_k − ∫_{v_{k+1}}^{v_k} D_k(t) dt + v_{k+1} q_{k+1} G_k(v_{k+1}),

where D_k is the derivative above.

**Lemma B (the top buyer can be TRI(∞)).** Let buyer 0 be TRI(v_0, q_0) with a_0 = α, and let S be the Myerson revenue of the other buyers. Then OPT = v_0 q_0 + (1 − q_0) S = (1 − q_0)(α + S). For reserves r ≤ v_1, AR(r) depends on buyer 0 only through α (above v_1 only buyer 0 can exceed t, so the second-highest bid cannot); call the best such revenue g(α). Posting r = v_0 gives revenue at least v_0 q_0 = (1 − q_0) α. Hence

    OPT / AR ≤ (1 − q_0)(α + S) / max((1 − q_0) α, g(α)) ≤ (α + S) / max(α, g(α)),

and the right side is the ratio of the instance in which buyer 0 is replaced by TRI(∞) scaled by α. After rescaling, α = 1.

**Lemma C (the bottom buyer can be a point mass).** Replace the lowest buyer TRI(v_m, q_m) by the point mass at w = v_m q_m. Its contribution to OPT is unchanged (survival probability times w). Its atom constraint becomes h(w) + w G_{m−1}(w), where h is the AR curve of the other buyers; h is increasing by Lemma A, G_{m−1} is increasing, and w ≤ v_m, so the new constraint is at most the old one, A_m = h(v_m) + v_m q_m G_{m−1}(v_m). The other constraints do not involve this buyer. So OPT/AR does not decrease.

**Lemma D (monotonicity).** For a fixed reserve, second-price revenue max(r, X_2)·1[X_1 ≥ r] is non-decreasing in each buyer's value. Increasing v_k or a_k makes buyer k's value stochastically larger. Hence AR = sup_r AR(r) is non-decreasing in every v_k and a_k. Adding a buyer also does not decrease AR.

By Lemmas B and C, Γ_n is the supremum of (1 + S)/max(1, A_1, …, A_{n−1}) over the 2n − 3 parameters (v_1, a_1, …, v_{n−2}, a_{n−2}, w).

**Lemma E (remainder bound).** Let f(t) = P[X_2 > t] for K independent buyers with CDFs t/(t + a_j) at t. Then f''(t) ≥ −K(K−1)/(16 t²).

*Proof.* Put u_j = a_j/(t + a_j) = P[X_j > t], s = ln t, and let N be a sum of independent Bernoulli(u_j), so f = P[N ≥ 2]. Then du_j/ds = −u_j(1 − u_j) and ∂f/∂u_j = P[N_{−j} = 1], where N_{−j} omits buyer j. Hence f_s = −Σ_j u_j(1−u_j) P[N_{−j} = 1]. Since d/ds[−u_j(1−u_j)] = u_j(1−u_j)(1−2u_j) and ∂P[N_{−j} = 1]/∂u_i = P[N_{−ij} = 0] − P[N_{−ij} = 1],

t² f'' = f_ss − f_s = Σ_j u_j(1−u_j)(2−2u_j) P[N_{−j} = 1] + Σ_{i≠j} u_i(1−u_i) u_j(1−u_j) (P[N_{−ij} = 0] − P[N_{−ij} = 1]).

The first sum is non-negative. In the second there are K(K−1) ordered pairs, each at least −(1/4)(1/4). ∎

## Branch and bound

Coordinates x = v/(1+v), y = a/(1+a) map the parameter space to a unit cube; ∞ maps to 1. For a box:

1. **Lower bound on AR.** By Lemma D, AR of every instance in the box is at least L, the AR of the lower-corner instance. L is computed from Lemma A, with integrals bounded below by the midpoint rule minus its remainder, using f''(t) ≥ −K(K−1)/(16 t²) (Lemma E) for f(t) = P[X_2 > t] with K active buyers, or by right-endpoint sums (f is decreasing).
2. **The last buyer.** w is not split. It is swept downward; on [w', w''] the AR is at least max(L, Ψ(w')), where Ψ(w) = w + ∫_w^∞ P[X_2 > t] dt is increasing, and w'' bounds the buyer's contribution.
3. **Upper bound on OPT.** Either 1/L' + Σ_k s̄_{k−1} min(c̄_k / L', 1) (using v_k q_k ≤ AR), or the exact supremum of OPT over the box (OPT is monotone in each coordinate, so the supremum is reached at a computable corner).
4. **Induction at infinity.** Dropping buyer 0 leaves a triangular instance with n − 1 buyers, so OPT/AR ≤ 1/AR + Γ_{n−1}. A box with L ≥ 1/(target − Γ_{n−1}) is certified.

A box whose bound is at most the target is certified; otherwise it is split.

## Runs

`RESULTS.md` lists commands, box counts and controls. Controls with the target set below the known optimum (2.13605 for n = 3, 2.1595 for n = 4) leave uncertified boxes, as they should.

## Limitations

* Floating point: the branch and bound uses IEEE double precision with relative safety margins of 10^-9 on every comparison and computes probabilities as sums of positive terms. It does not use interval arithmetic with directed rounding, and it is not formally verified.
* No human referee has checked this work.
* The results concern triangular instances only. Whether triangular instances are worst-case among regular distributions is a conjecture of Jin et al.

## Use of AI

The lemmas, code and text were produced with the help of an AI model (Anthropic Claude). The maintainer directed the work, published it and is responsible for it. The full process, including corrections, is in `docs/AI_ASSISTED_WORKFLOW.md`; the independent re-checks of earlier results are in `docs/VERIFICATION_OF_PRIOR_RESULTS.md`.

## References

* J. Hartline, T. Roughgarden. Simple versus optimal mechanisms. EC 2009.
* Y. Jin, P. Lu, Z. G. Tang, T. Xiao. Tight revenue gaps among simple mechanisms. SIAM J. Comput., 2020. arXiv:1804.00480.
* Y. Jin, P. Lu, Q. Qi, Z. G. Tang, T. Xiao. Tight approximation ratio of anonymous pricing. STOC 2019. arXiv:1811.00763.
* mithril-logic/anonymous-reserve-gap: certified OPT/AR ≥ 2.16364 on an 11-buyer triangular instance. https://github.com/mithril-logic/anonymous-reserve-gap
* econcs-bench, problem "Revenue Gap Between Myerson and Anonymous Reserves". https://github.com/aieconcs/econcs-bench
