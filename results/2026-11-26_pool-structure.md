# Structure of the AC problem pool

- Author: lunarjg (with Claude)
- Date: 2026-11-26
- Tool: Claude (Claude Code)
- Related problems: all `ac-*` problems, snapshot 2026-11-26T07:05Z
- Status: unverified — computed with `code/01_build_pool.py` and `code/02_ms_classes.py`

## Summary

All 10,115 problems are balanced presentations on 2 generators. At the snapshot,
7,443 were solved and 2,672 unsolved.

| Type | Solved | Unsolved |
|---|---:|---:|
| Miller–Schupp MS(1, w) | 287 | 0 |
| Miller–Schupp MS(n, w), n = 2..10 | 885 | 2,191 |
| AK(2) | 3 | 0 |
| AK(3)–AK(7) | 0 | 9 |
| other | 6,268 | 472 |

MS(n, w) = ⟨x, y | x⁻¹yⁿx = y^(n+1), x = w⟩ with w of x-exponent sum 0 (Miller–Schupp 1999:
always the trivial group). "Type" is recognized up to swapping/inverting generators, cyclic
rotation, inversion and order of relators.

## Grid structure of the MS problems

The MS problems come in grids: the same w appears for several n. 293 words w appear for at
least 4 values of n. Typically n = 1 is solved and n ≥ 2 is unsolved, for example:

| w (normalized) | n = 1 | n = 2..10 |
|---|---|---|
| x⁻³y⁻¹x³y⁻¹ | solved (33 moves) | all unsolved |
| x⁻³y⁻²x²yxy | — | all unsolved (contains `ac-00007` at n = 4) |

## AK(n) in the pool

| n | ids | status |
|---|---|---|
| 2 | ac-04359, ac-08327, ac-09594 | solved |
| 3 | ac-00399, ac-06279, ac-06945 | unsolved (AC and stable AC) |
| 4 | ac-00472 | unsolved |
| 5 | ac-00449, ac-02839 | unsolved |
| 6 | ac-06362 | unsolved |
| 7 | ac-03247, ac-04302 | unsolved |

See [2026-11-26_Rn11-is-AKn.md](2026-11-26_Rn11-is-AKn.md): 159 more unsolved problems are
AC-equivalent to AK(3)–AK(10).
