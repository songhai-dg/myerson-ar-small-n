# How this result was produced: an AI-assisted research log

This document records how the result was obtained, step by step, including what failed and what we got wrong. We publish it because the method is part of the contribution, and because a reader deciding whether to trust an AI-assisted proof should be able to see exactly what the AI did and how each step was checked.

* **AI model:** Anthropic Claude, used through a chat interface with a Linux sandbox (code execution, web search).
* **Hardware:** a cloud VM with 2 CPU cores, no GPU.
* **Data:** none. Everything is computed from definitions.
* **Human role:** choosing the goal (an open problem in economics that an AI can attack with computation alone), steering, deciding what to publish, and publishing it. The maintainer is responsible for the release.
* **Elapsed time:** about one night and one morning of interaction, plus later re-runs.

## Ground rule: every claim must be checkable by a program

AI systems can produce confident but wrong mathematics. We therefore only kept claims that a program could check independently of the reasoning that produced them:

| kind of claim | how it is checked |
|---|---|
| "this instance has ratio ≥ x" | exact rational arithmetic (`src/certificate_exact.py`), no floating point |
| "no instance in this family exceeds x" | branch and bound (`src/branch_and_bound.c`) plus control runs that must fail |
| a structural lemma | written proof in `PROOF.md` plus a numerical test on random instances (`src/lemma_check.py`) |
| "this is new" | literature and web search, and crediting everything we found |

## Step by step

### 0. A warm-up that failed

Before this problem we tried another open question from the literature that AI search had recently improved: the worst case of the *random-offerer mechanism* in bilateral trade, where an AlphaEvolve-based search had reached a ratio of 2.0749. Our own evolutionary search, with hand-designed seeds, reached only 1.865. Conclusion recorded at the time: raw compute was not the bottleneck; ideas were. We moved on.

### 1. Choosing the problem

We read the open problems collected by the EC 2026 workshop *AI-Driven Research in EconCS* ([aieconcs/econcs-bench](https://github.com/aieconcs/econcs-bench)). We picked "Revenue Gap Between Myerson and Anonymous Reserves" because its objective is computable exactly for any candidate instance: progress can be verified, not argued.

### 2. Writing an evaluator and reproducing known values first

The first program computed OPT and AR for any instance of triangular distributions. Before searching, it had to reproduce known numbers:

* 2 buyers: ratio 2 (Hartline–Roughgarden). Reproduced.
* The 4-buyer instance of Jin, Lu, Tang, Xiao: 2.1596. Reproduced.

### 3. Searching

* A random hill climb in C first reached 2.1630 with 6 buyers.
* Reformulating the problem as "maximize OPT subject to AR(r) ≤ 1 for every reserve r" and solving it with a constrained optimizer (SLSQP) gave a clean sequence: 2.159606 (4 buyers, independently re-finding the Jin et al. optimum from random starts), 2.163199 (5), 2.163604 (6), 2.163641 (9).
* Earlier, the hill climb had suggested a plateau at 6 buyers. The constrained optimizer showed that this was the search getting stuck. We corrected the claim.

### 4. Certifying the lower bound exactly

The 9-buyer instance was rounded to finite decimals and checked with exact rational arithmetic on a grid of about 1.9 million points, with all probabilities rounded upward wherever they enter the bound on AR. Result: OPT/AR ≥ 2.163638.

### 5. The literature check, and a correction

At this point we believed the lower bound 2.1636 was new. A deeper search, done before writing anything for publication, found that it was not:

* the public repository [mithril-logic/anonymous-reserve-gap](https://github.com/mithril-logic/anonymous-reserve-gap) had already certified 2.1636405 with an 11-buyer instance of the same chain construction;
* it also credits an earlier public 5-buyer certificate of 2.16310706;
* Lemma A, the reserve-at-an-atom property, is Lemma 9 of Jin et al.

We therefore reclassified our lower bound as an **independent reproduction** and looked for what remained new. The public lower-bound work explicitly makes no upper-bound claims and gives no optimal values for 3 or 4 buyers. That became our target.

### 6. Structural lemmas

Analyzing the optimal instances showed a rigid structure: every atom constraint is tight, the top buyer behaves like the equal-revenue distribution, the bottom buyer like a point mass. We turned these observations into Lemmas B, C and D (see `PROOF.md`) and checked Lemmas A, C and the AR recursion numerically on 40 random instances at 20-digit precision, with no violation.

### 7. Branch and bound

The lemmas reduce n buyers to 2n − 3 parameters. A first version proved Γ₃ ≤ 2.13610 and Γ₄ ≤ 2.16000 (250 million boxes). Three improvements, each re-tested on the known cases before use, made it faster and tighter:

1. the last buyer's value is swept analytically instead of being split;
2. the exact supremum of OPT over a box is used instead of a coarse bound;
3. the split direction is chosen by estimating which child box becomes easier.

### 8. Controls

A proof program that always says "proved" is useless. We ran it with targets **below** the true optimum (2.13605 for n = 3, 2.1595 for n = 4). Both runs correctly refused to complete, leaving over a million uncertified boxes each.

### 9. A floating-point problem, found and fixed

While testing coordinates for very large parameter values we found that computing a probability as 1 − (product) loses precision when the product is close to 1. This did not affect the earlier conclusions (the error was many orders of magnitude below the safety margins), but we rewrote all probability computations as sums of positive terms, increased the safety margins 1000-fold to 10⁻⁹, and re-ran every proof from scratch. The published numbers come from this final version.

### 10. What did not work: five buyers

For n = 5 the search space has 7 dimensions, and a region where four buyers are much larger than the top one degenerates into "the 4-buyer problem plus a small correction". Two CPU cores for several minutes did not get through this region even with a loose target of 2.18. Our rough estimate is tens to hundreds of CPU-hours, or a new mathematical idea for that region. We stopped and say so.

## Mistakes we made and corrected

1. **Claiming novelty too early.** We twice described the 2.1636 lower bound as new before the literature check found prior public work. Corrected in all documents; prior work is credited.
2. **A false plateau.** "No gain after 6 buyers" was an artifact of a weak search; the constrained optimizer showed small but real gains up to about 9 buyers.
3. **Floating-point cancellation** in an early version of the proof code (Step 9). Fixed and re-run.
4. **A missing integral term** in an intermediate version of the improved prover made it fail to converge; the bug was found because the program did not reach the already-known result, which is exactly what the reproduction-first rule is for.

## What a human expert should check first

If you want to audit this work, these are the points where an error would matter most:

1. the proof of Lemma B (reduction of the top buyer) and Lemma C (reduction of the bottom buyer) in `PROOF.md`;
2. the induction step at infinity in the branch and bound (`L0` in `src/branch_and_bound.c`);
3. Lemma E (the second-derivative bound used for the midpoint-rule remainder). The first public version only checked it numerically; the proof was added on 2026-12-23;
4. floating-point safety: a re-implementation in interval arithmetic would settle it.
