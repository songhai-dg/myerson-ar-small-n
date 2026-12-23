# Runs

Build: `gcc -O3 -march=native -o bnb src/branch_and_bound.c -lm`

Usage: `./bnb M TARGET L0 seconds x0lo x0hi min_width NMAX [checkpoint] [smart_split=1] [coord=0]`

* M = number of buyers other than the top one (n = M + 1, n ≥ 3).
* L0 = 1 / (TARGET − upper bound for n − 1 buyers).
* x0lo, x0hi restrict the first coordinate, so a run can be split into slices.
* With a checkpoint file, a run that hits the time limit saves its stack; running the same command again resumes it.

All runs below use the released program (safety margins 10^-9) on a 2-core cloud VM.

## n = 3: Γ_3 ≤ 2.13608 (uses Γ_2 = 2)

```
./bnb 2 2.13608 7.35 50 0 1 1e-9 1024 "" 1 0
boxes=155911 certified=77956 uncertified=0 stack=0  COMPLETE  (0.4 s)
```

## n = 4: Γ_4 ≤ 2.15970 (uses Γ_3 ≤ 2.13608, L0 = 42.337)

```
./bnb 3 2.1597 42.337 560 0 0.65 1e-7 256 ck_a.bin 1 0
boxes=16693957  certified=8346979   uncertified=0 vol_done=0.65  COMPLETE  (78 s)

./bnb 3 2.1597 42.337 560 0.65 1 1e-7 256 ck_b.bin 1 0      (resumed from checkpoint until COMPLETE)
boxes=338413399 certified=169206700 uncertified=0 vol_done=0.35  COMPLETE  (1315 s)
```

The two slices cover the whole cube (vol_done 0.65 + 0.35 = 1).

## Controls (target below the true optimum; must not complete)

```
./bnb 2 2.13605 7.35 8 0 1 1e-6 512 "" 1 0
uncertified=1297014  INCOMPLETE

./bnb 3 2.1595 42.5 170 0.62 0.68 2e-5 256 "" 1 0
uncertified=2334778  INCOMPLETE
```

## Lower bounds (exact rational arithmetic)

```
cd src
python3 certificate_exact.py 3000000 3    # Gamma >= 2.136076
python3 certificate_exact.py 3000000 4    # Gamma >= 2.159604
```

`triangle_instances.txt` holds the instances (rows `v_i q_i`; the TRI(∞) buyer is implicit). The n = 3 and n = 4 instances agree with those of Jin, Lu, Tang, Xiao.

## Numerical checks

```
python3 src/lemma_check.py               # Lemmas A, C and the recursion on random instances: violations: 0
python3 src/second_derivative_check.py   # Lemma E (midpoint remainder): bound and identity
```

## Numerical search

```
cd src
python3 search_constrained.py 4 1 20     # n = 5; writes c4_1.txt
python3 search_two_kink.py 4 1 5         # two-kink regular distributions, started at start_n9.txt
```

These floating-point searches produce the "numerical optimum" figures for n ≥ 5. They suggest instances and certify nothing.

## n = 5

Not completed. With TARGET = 2.18, two cores for five minutes did not leave the region where the other buyers are much larger than buyer 0, in which the problem degenerates to the n = 4 case plus a small correction.
