# Search on the unsolved problems with broad endpoints

`code/cpp/acs2.cpp` searches best-first modulo Aut(F₂). A step replaces a relator by the cyclic
reduction of a product of signed cyclic forms of the two relators; the pair is then reduced by
greedy Whitehead moves. A state is an endpoint if it is AC-trivial by a result already in the
manuscript: total cyclic length at most 12, a primitive relator, some MS(1,w), a BS(m,m+1) relator
with the other relator in a proved one-sided class (x-length one, Theorems 4.2/4.4/4.6, or one of
the 54 solved σ-orbits, `code/cpp/solved_classes.txt`), or a power relator x⁻²yᵈxy⁻ᵈ with the other
relator passing the exact local test. Its class and power tests agree with the Python
implementations on 6,000 random cases.

| Run | Targets | Cap | Time each | Endpoint reached |
|---|---:|---:|---:|---:|
| Solved problems, random sample (seed 20261127) | 400 | L+10 | 10 s | 400 |
| Unsolved targets (`code/cpp/targets_unsolved.txt`) | 1,403 | L+10 | 30 s | 0 |
| Unsolved targets 1–400 exhausted at L+10 | 285 | L+16 | 60 s | 0 |
| Unsolved targets with macro moves (`MACRO=1`) | 1,403 | L+10 | 30 s | 0 |

L is the starting total cyclic length. The unsolved targets are a shortest problem in each unsolved
σ-orbit of Miller–Schupp problems, excluding the eight AK(n) orbits, and every unsolved problem
labelled other. The search ran out of queued states (under the deduplication and the pre-reduction cutoff L+16) for 285 of targets 1–400, 104 of
551–700 and 118 of 1171–1403 (counts for the other ranges were not collected), and for 33 targets
also below L+16. Targets 401–1403 ran in separate cloud sessions with `code/cpp/sweep_chunk.sh`;
the summaries for targets 1–400, the L+16 run and the calibration are in
`data/sweep_2026-11-27/`. With `MACRO=1` the search also replaces one relator by a normal form of its class in the quotient by
the other, when that one is a power relator (d ≥ 2) or a BS(m,m+1) relator (m ≥ 2) after a basis
change; `code/cpp/test_macro.py` checks these normal forms against an independent implementation.
With macro moves the queue ran empty for 919 of the 1,403 targets (213, 164, 144, 157, 126, 115 in
the ranges 1–303, 304–523, 524–743, 744–963, 964–1183, 1184–1403). Apart from macro moves only
products of rotations are used, so the runs do not exclude longer paths or products with other
conjugates.

## Length barriers

`python3 -I code/barrier_stats.py DATA_DIR` counts blocked pairs: those for which every
simultaneous Whitehead minimum has a positive first-product gap, even after length-preserving
basis changes.

| Problems | Blocked |
|---|---:|
| Solved | 297 / 7,443 (4%) |
| Unsolved | 2,146 / 2,672 (80%) |
| Unsolved Miller–Schupp, k = 3 | 135 / 524 |
| Unsolved Miller–Schupp, k = 5 | 956 / 1,016 |
| Unsolved Miller–Schupp, k ≥ 7 | 643 / 651 |

## Boundary of Theorem 4.6(i)

For n ≤ 10 the classes (d, n+1−d) with d ∤ n and d ∤ n+1 present in the pool are solved for
(n,d) = (5,4), (6,4), (8,6), (9,6), the orbits of R(5,1,4), R(6,2,4), R(8,2,6), R(9,3,6), and
unsolved for d = n−1 (n = 4, 6, 7, 8, 9, 10) and (n,d) = (7,5), (9,7), (10,8). These four solved
orbits are exactly the solved k = 3 orbits not covered by Theorem 4.6 or by Sneiderman's results.
