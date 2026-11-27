# Solved-pool coverage

The November 26, 2026 snapshot at 07:05 UTC contains 7,443 solved AC problems. The
[manuscript](../proof-track/main.pdf) accounts for the 1,172 solved Miller–Schupp
problems by class and for the three AK(2) problems by the reduction of R(2,1,1).
The remaining 6,268 were originally labelled “other”.

| First applicable reduction | Additional problems |
|---|---:|
| Direct primitive, short-pair, or fixed-relator test | 899 |
| One non-increasing product followed by a primitive or fixed-relator test | 694 |
| Additional short-pair hit after one non-increasing product | 1 |
| Two non-increasing products | 284 |
| Archived paths | 4,390 |
| Total | 6,268 |

The [follow-up audit](2026-11-27_solved-followup.md) gives the first two passes and the
two length-five Miller–Schupp orbits. The [length-barrier audit](2026-11-27_length-barriers.md)
gives the next pass and examples where a length increase is necessary.

## Path archive

The [archive](2026-11-27_solved-coverage-paths.json.gz) covers 4,390 problem IDs using
4,282 representatives. Of the IDs, 3,047 have direct paths to a BS(1,2) reduction and
1,331 have direct paths to a primitive relator. The final 12 join those paths using
common basis changes. The verifier checks each product of signed cyclic forms, the
common basis reductions, membership in a representative's group, and the terminal
condition. The common basis changes preserve AC-triviality by Lemma 2.2 of the manuscript.
For the 12 joining paths, the verifier reduces each unimodular exponent-sum matrix
to the identity. Any two lifts of the same matrix differ by an inner automorphism,
so equality of the resulting signed cyclic pairs up to signed basis change gives
the required equivalence.

Three representatives, ac-05823, ac-06073, and ac-03433, also share a degree-one
conjugacy class after fixing a relator of torus-knot type T(5,2). Their cyclic
x-residues are (1,4,2,2,4). A primitive target with that syllable length would have
x-residues in {2,3}. The archived paths go through different quotients.

## Reproduction

From the repository root, put the official manifest at commit
`a0fd6e6f52d82c93ccc06ab91d81e8fa3678256e` under the data directory as documented
in the [analysis instructions](../code/README.md). Use
`results/data/snapshot_ac_2026-11-26T0705Z.json` as `DATA_DIR/snap_ac.json`.

```bash
python3 -I code/01_build_pool.py DATA_DIR
python3 -I code/verify_solved_coverage.py DATA_DIR
```

The verifier also reruns the short reduction passes and checks that their complement
within the solved “other” cases is exactly the archive's set of IDs. The snapshot
labels determine the scope of the audit. The paths give reconstructed proofs of
AC-triviality for those IDs.
