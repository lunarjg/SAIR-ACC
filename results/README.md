# Results index

| File | Summary | Status |
|---|---|---|
| [2026-11-26_pool-structure.md](2026-11-26_pool-structure.md) | what the 10,115 pool problems are (MS grids, AK(n), other) | unverified (computed) |
| [2026-11-26_one-sided-classes.md](2026-11-26_one-sided-classes.md) | Lemmas A, B; Theorems 1–2: one-sided classes via BS(n,n+1); exact solved/unsolved separation | unverified |
| [2026-11-26_two-step-families.md](2026-11-26_two-step-families.md) | Theorems 3–4: classes (1,n) and (⌊n/2⌋,⌈n/2⌉) are AC-trivial for all n (Theorem 3 is equivalent to Shehper et al. Thm. 3); two-step search finds nothing in unsolved classes | unverified |
| [2026-11-27_length-barriers.md](2026-11-27_length-barriers.md) | Two-product audit, an exact overlap test, and six paths that cross a blocked Whitehead minimum | paths and counts checked locally |
| [2026-11-27_solved-followup.md](2026-11-27_solved-followup.md) | Remaining solved MS orbits, an exact local conjugacy test, and applications beyond the original MS labels | representative paths and counts checked locally |
| [2026-11-27_solved-coverage.md](2026-11-27_solved-coverage.md) | Coverage of all 7,443 solved problems in the frozen snapshot, including 4,390 archived cases | paths and coverage checked locally |
| [2026-11-27_unsolved-sweep.md](2026-11-27_unsolved-sweep.md) | Search with broad endpoints on 1,403 unsolved targets (none reached), calibration on 400 solved problems, length-barrier counts, boundary of Theorem 4.6(i) | counts reproduced locally; targets 401–1403 run in cloud sessions |
| [2026-11-29_rank2-policy-beam.md](2026-11-29_rank2-policy-beam.md) | Fixed-rank PPO and beam search on frozen AC targets and solved controls | three control paths passed the local official verifier |
| [2026-11-26_Rn11-is-AKn.md](2026-11-26_Rn11-is-AKn.md) | Theorem 5: x ↦ xy carries R(n,1,1) to a presentation AC-equivalent to AK(n) (n ≥ 2); with Myasnikov–Myasnikov–Shpilrain 2002, R(n,1,1) ~ AK(n) and 159 unsolved pool problems are AC-equivalent to AK(3)–AK(10); AK-like families | unverified |

The Proof Track draft collecting these results is `proof-track/main.pdf`.

Frozen data in `data/`:

- `snapshot_ac_2026-11-26T0705Z.json` — public solved/unsolved snapshot used for all numbers above
- `ms_classes_2026-11-26.csv` — every MS problem with n, w, x-length k and class key (merged with
  its σ-image; words are written with `X` = x⁻¹ and `Y` = y⁻¹)
- `twostep_k3_2026-11-26.txt`, `twostep_k5_2026-11-26.txt` — output of the two-step searches
  (hits and totals; settings in `code/run_twostep.py`)
- `sweep_2026-11-27/` — summaries of the `acs2` runs in `2026-11-27_unsolved-sweep.md`
- `SHA256SUMS` — checksums of the files above (`sha256sum -c SHA256SUMS` inside `results/data/`)

Status "unverified" here means: proofs written with Claude and numbers reproduced with `code/`,
but no team member has checked the proofs yet.
