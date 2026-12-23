# Independent verification of earlier results

Part of the value of this repository is that it independently re-computes earlier published or public claims about this problem, with different code and, where possible, a different method. Every check below can be re-run with the scripts in `src/`.

## Summary

| claim | source | our check | method | agrees? |
|---|---|---|---|---|
| Γ ≥ 2 (two buyers) | Hartline & Roughgarden, EC 2009 | ratio exactly 2 for two buyers, and no triangular 2-buyer instance does better | evaluator; short proof in `PROOF.md` | yes |
| 3-buyer instance, ratio 2.1361 | Jin, Lu, Tang, Xiao, SICOMP 2020 | 2.136076 certified; optimum over all 3-buyer triangular instances is at most 2.13608 | exact certificate; branch and bound | yes, and shown optimal within triangular instances |
| 4-buyer instance, ratio 2.1596 | Jin, Lu, Tang, Xiao, SICOMP 2020 | 2.159604 certified; optimum over all 4-buyer triangular instances is at most 2.15970 | exact certificate; branch and bound | yes, and shown optimal within triangular instances |
| best reserve at an atom (Lemma 9) | Jin, Lu, Tang, Xiao, SICOMP 2020 | derivative formula re-derived; checked on 40 random instances | written proof; `src/lemma_check.py` | yes |
| Γ ≥ 2.1636405 with an 11-buyer chain | mithril-logic/anonymous-reserve-gap (GitHub, 2026) | 9-buyer instance certified at 2.163638; optimizer limit 2.163641 | exact certificate; constrained optimization | yes |
| chain values 2.163199 (5 buyers), 2.163604 (6) | mithril-logic/anonymous-reserve-gap | 2.163199 and 2.163604 | constrained optimization from random starts | yes, to all printed digits |
| 5-buyer certificate 2.16310706 (recomputed by mithril-logic as 2.16309683) | public PR credited by mithril-logic | 5-buyer instance certified at 2.163190 | exact certificate | consistent (ours is a different, slightly better 5-buyer instance) |

## Notes on each check

### The 3- and 4-buyer instances of Jin, Lu, Tang, Xiao

Our constrained optimizer, started from random points with no knowledge of their instances, converged to ratios 2.136077 (3 buyers) and 2.159606 (4 buyers), matching the published values. The branch and bound then showed that no 3-buyer triangular instance exceeds 2.13608 and no 4-buyer triangular instance exceeds 2.15970. So their instances are not just good examples: they are optimal among triangular instances, up to the stated precision. Their paper did not claim this.

### The 2.16364 chain

The structure of our optimal instances matches the chain described by mithril-logic: a top equal-revenue buyer, a decreasing sequence of triangular buyers whose atom constraints AR(v_k) = 1 are all tight, and a point mass at the bottom. We found this structure independently, before we knew of their repository, and our per-n values agree with theirs. The exact certificate in `src/certificate_exact.py` uses a different code base (Python fractions on a uniform grid with upward rounding), so the agreement is a genuine second check.

### What we could not verify

* Whether triangular instances are worst-case among all regular distributions (conjectured by Jin et al.). Our test with a richer two-kink family found no improvement, but this is evidence only.
* The upper bound Γ ≤ 2.6202 (Jin, Lu, Qi, Tang, Xiao). This is an analytic result outside the scope of our programs.
