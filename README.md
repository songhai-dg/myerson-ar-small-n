# Myerson vs. Anonymous Reserve: the 3- and 4-buyer cases, settled within triangular instances

**An AI-assisted, fully reproducible study of the revenue gap between Myerson's optimal auction and the second-price auction with an anonymous reserve.**

An open-source project of the **CUFE Institute for AI & Digital Finance (CUFE AI²F)**, Central University of Finance and Economics, Beijing
中央财经大学人工智能与数字财经研究中心 开源项目 · [https://ai2f.org.cn](https://ai2f.org.cn/) · [中文说明 README_zh.md](README_zh.md)

![Within triangular instances, n = 3 and n = 4 are now settled](figures/fig1_ratio_by_buyers.png)

---

## In one paragraph

Sell one item to n buyers with independent, regular value distributions. Myerson's auction maximizes revenue (OPT) but treats buyers differently; the second-price auction with one reserve price for everyone (AR) is what most real auctions use. How much revenue can the simple auction lose in the worst case? The ratio Γ = sup OPT/AR is a well-known open problem in algorithmic mechanism design: it is known that **2.16364 ≲ Γ ≤ 2.6202**. All known lower-bound constructions use *triangular* distributions. This repository proves, with a computer-assisted branch and bound, that **within triangular instances the worst ratio is exactly 2 for two buyers, lies in [2.136076, 2.13608] for three buyers and in [2.159604, 2.15970] for four buyers.** So the classical 3- and 4-buyer constructions of Jin, Lu, Tang and Xiao (SICOMP 2020) are optimal among triangular instances, and any triangular instance that beats 2.1597 needs at least five buyers. As far as we could find, these upper bounds are new.

## Main results

| buyers n | lower bound (exact rational arithmetic) | upper bound (branch and bound) | status |
|---|---|---|---|
| 2 | 2 | 2 | settled (short proof in [PROOF.md](PROOF.md)) |
| 3 | 2.136076 | **2.13608** | gap below 4×10⁻⁶; upper bound new |
| 4 | 2.159604 | **2.15970** | gap below 10⁻⁴; upper bound new |
| 5 | 2.163190 | open | numerical optimum 2.163199 |
| 6 | 2.163595 | open | numerical optimum 2.163604 |
| 9 | 2.163638 | open | numerical optimum 2.163641 |
| any n (Γ itself) | ≈ 2.16364 (prior work, [mithril-logic](https://github.com/mithril-logic/anonymous-reserve-gap)) | 2.6202 (prior work, Jin et al. STOC 2019) | open |

What is new here: the upper-bound column for n = 3 and n = 4, three structural lemmas used to reduce the search (Lemmas B, C, D, plus a remainder bound, Lemma E, in [PROOF.md](PROOF.md)), and an independent reproduction of every earlier numerical claim we could check.

What is **not** new here: the lower bound ≈ 2.16364 on Γ (first published in the public repository [mithril-logic/anonymous-reserve-gap](https://github.com/mithril-logic/anonymous-reserve-gap)), the 3- and 4-buyer instances (Jin, Lu, Tang, Xiao), and Lemma A (Lemma 9 of Jin et al.). We reproduce and credit them.

## The problem in context

![Known bounds on the gap over time](figures/fig2_history_of_bounds.png)

* **Hartline and Roughgarden (EC 2009)** introduced the question and showed 2 ≤ Γ ≤ 4.
* **Alaei, Hartline, Niazadeh, Pountourakis, Yuan** (arXiv 2015; GEB 2019) brought the upper bound to e.
* **Jin, Lu, Qi, Tang, Xiao** (arXiv 2018; STOC 2019) proved Γ ≤ 2.6202 (via the tight anonymous-pricing ratio C*).
* **Jin, Lu, Tang, Xiao** (arXiv 2018; SIAM J. Comput. 2020) disproved the conjecture Γ = 2 with triangular instances: 2.1361 with three buyers, 2.1596 with four. They conjectured that the worst case is triangular and needs infinitely many buyers.
* **mithril-logic/anonymous-reserve-gap** (GitHub, 2026) certified Γ ≥ 2.1636405 with an 11-buyer triangular chain.
* **facebookresearch/atlas-lean** (GitHub, 2026): pull requests formalising in Lean the values of the specific 3- and 4-buyer instances of Jin et al. These concern the lower bounds; they do not bound all triangular instances from above.
* The question is listed as an open problem in **econcs-bench**, the benchmark of the EC 2026 workshop *AI-Driven Research in EconCS*: [aieconcs/econcs-bench](https://github.com/aieconcs/econcs-bench).

This repository does not move the bounds on Γ. It answers a narrower question that the benchmark lists as progress: **what is the exact gap for a fixed number of buyers?**, here restricted to triangular instances.

## How the proof works (short version)

Three facts reduce an n-buyer triangular instance to 2n − 3 free parameters:

1. **Lemma A, the best reserve is at an atom** (Jin et al., Lemma 9). Between two consecutive atoms the AR revenue strictly increases, so only finitely many reserve prices matter.
2. **Lemma B, the top buyer can be the equal-revenue distribution** F(p) = p/(p+1).
3. **Lemma C, the bottom buyer can be a point mass.**
4. **Lemma D, monotonicity.** AR is non-decreasing in every buyer's parameters, so the lower corner of a box bounds AR on the whole box.

![The best reserve is always at an atom](figures/fig3_reserve_revenue_curve.png)

Then a branch and bound splits the remaining parameter cube into boxes and proves for each box that OPT/AR stays below the target. The last buyer's value is swept analytically instead of being split, and boxes far out at infinity are handled by induction on n.

![Proof that 3 buyers cannot beat 2.13608](figures/fig5_branch_and_bound_n3.png)

For n = 3 this takes 155,911 boxes and under a second; for n = 4 it takes about 355 million boxes and 23 CPU-minutes on a 2-core cloud machine. Two control runs, with the target deliberately set below the true optimum, correctly fail to complete. Details: [PROOF.md](PROOF.md), [RESULTS.md](RESULTS.md).

## Why five buyers is where the gain stops

![Each extra buyer adds less](figures/fig4_contributions_decay.png)

In the best 9-buyer instance every atom constraint AR(v_i) = 1 is tight, and each additional buyer contributes less than the previous one, with an accelerating drop (each of the last two adds less than one eighth of its predecessor). Numerically, the optimum over triangular instances saturates at about 2.16364: 2.159606 (4 buyers), 2.163199 (5), 2.163604 (6), 2.163641 (9). Two falsification tests, random starts with very different shapes and a richer family of regular distributions with two kinks in the revenue curve, found nothing higher. This is **evidence, not proof**: the upper bound for n ≥ 5 remains open.

## How this was produced: AI-assisted research, checked by programs

![Workflow](figures/fig0_workflow.png)

The search, the lemmas, the proof code and these documents were produced with an AI model (Anthropic Claude), directed and published by the maintainer. We make this explicit because the method is part of the contribution: a single researcher without a GPU and without data, working on a problem selected by experts as "ripe for AI", obtained a result that anyone can re-check in minutes.

The full account, including what failed and what we got wrong and corrected, is in [docs/AI_ASSISTED_WORKFLOW.md](docs/AI_ASSISTED_WORKFLOW.md). The independent re-checks of earlier published claims are in [docs/VERIFICATION_OF_PRIOR_RESULTS.md](docs/VERIFICATION_OF_PRIOR_RESULTS.md).

## Reproduce everything

```bash
# upper bounds (C, no dependencies)
gcc -O3 -march=native -o bnb src/branch_and_bound.c -lm
./bnb 2 2.13608 7.35 50 0 1 1e-9 1024 "" 1 0                  # n = 3, < 1 s, prints COMPLETE
./bnb 3 2.1597 42.337 560 0 0.65 1e-7 256 ck_a.bin 1 0        # n = 4, slice 1
./bnb 3 2.1597 42.337 560 0.65 1 1e-7 256 ck_b.bin 1 0        # n = 4, slice 2 (re-run until COMPLETE)

# lower bounds (Python standard library only, exact rationals)
cd src && python3 certificate_exact.py 3000000 4               # Gamma >= 2.159604

# numerical checks of the lemmas
pip install mpmath && python3 src/lemma_check.py && python3 src/second_derivative_check.py

# numerical search (floating point; suggests instances, certifies nothing)
pip install scipy && python3 src/search_constrained.py 4 1 20   # n = 5
python3 src/search_two_kink.py 4 1 5                            # regular distributions beyond triangles

# figures
pip install matplotlib numpy
DUMP=figures/boxes_n3.txt ./bnb 2 2.13608 7.35 50 0 1 1e-9 1024 "" 1 0   # box list for Fig. 5
python3 figures/make_figures.py
```

## Limitations, stated plainly

* **Computer-assisted, not interval arithmetic.** The branch and bound uses IEEE double precision with 10⁻⁹ relative safety margins and sums of positive terms only. It is not a formally verified proof. Re-running it in interval arithmetic is the natural next step.
* **Triangular instances only.** Whether triangular instances are worst-case among all regular distributions is a conjecture of Jin et al.
* **n ≥ 5 is open.** The branch and bound did not finish for five buyers on two CPU cores; we explain why in [RESULTS.md](RESULTS.md).
* **No human referee** has reviewed this work yet. Issues and corrections are welcome.

## Cite this work

```bibtex
@software{cufe_ai2f_myerson_ar_small_n_2026,
  title        = {Myerson vs. Anonymous Reserve: the 3- and 4-buyer cases, settled within triangular instances},
  author       = {Chen, Bo},
  organization = {CUFE Institute for AI \& Digital Finance, Central University of Finance and Economics},
  year         = {2026},
  url          = {https://github.com/songhai-dg/myerson-ar-small-n},
  note         = {AI-assisted (Anthropic Claude); computer-assisted proof}
}
```

GitHub also reads [CITATION.cff](CITATION.cff) ("Cite this repository" in the sidebar).

## About CUFE AI²F

The **CUFE Institute for AI & Digital Finance** (中央财经大学人工智能与数字财经研究中心) is based at the National Academy of Finance and Economic Strategy of the Central University of Finance and Economics, Beijing. It works at the intersection of artificial intelligence, digital finance, carbon markets and economic decision support, and releases open research tools. Website: [ai2f.org.cn](https://ai2f.org.cn/).

## Keywords

mechanism design · auction theory · Myerson auction · optimal auction · anonymous reserve · second-price auction · Vickrey auction with reserve · revenue gap · approximation ratio · simple versus optimal mechanisms · regular distributions · triangular distributions · equal-revenue distribution · prophet inequality · algorithmic game theory · economics and computation · EconCS · computer-assisted proof · branch and bound · certified computation · exact rational arithmetic · AI for science · AI for mathematics · AI-assisted research · LLM · Claude · econcs-bench · 机制设计 · 拍卖理论 · 最优拍卖 · 保留价 · 计算机辅助证明 · AI 辅助科研

## License

MIT. See [LICENSE](LICENSE).
