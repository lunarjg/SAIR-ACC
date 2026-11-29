# Analysis code

The analysis scripts use the Python 3 standard library. The optional GPU policy uses PyTorch.
Run the analysis scripts from the repository root. Downloaded data goes to `data/`
(git-ignored); treat it as untrusted input and run Python with `-I`.

## Pipeline

```bash
code/fetch_data.sh data
```

```bash
python3 -I code/01_build_pool.py data
```

```bash
python3 -I code/02_ms_classes.py data
```

```bash
python3 -I code/03_report.py data --whitehead
```

| Step | What it does | Output |
|---|---|---|
| `fetch_data.sh` | clones the official repo, downloads the public solved/unsolved snapshot | `data/official/`, `data/snap_ac.json`, `data/snap_sac.json` |
| `01_build_pool.py` | joins problems with the snapshot; tags AK(n), Miller–Schupp MS(n), other | `data/pool.json` |
| `02_ms_classes.py` | for MS(n,w): cyclic Britton x-length of x^-1 w in BS(n,n+1) and the one-sided class key | adds `ms` to `pool.json`, writes `data/ms_classes.csv` |
| `03_report.py` | class tables, unsolved k=3 classes as R(n,α,β), Whitehead families | stdout |

The snapshot changes as teams solve problems. To reproduce the numbers in `results/` exactly,
replace `data/snap_ac.json` with `results/data/snapshot_ac_2026-11-26T0705Z.json`.
`fetch_data.sh` checks out the official repository at commit
`a0fd6e6f52d82c93ccc06ab91d81e8fa3678256e` (override with `OFFICIAL_COMMIT=HEAD`); its
`competition/tools/verifier/data/manifest.json` has SHA-256
`dc8587d7dc6855edfb8aad087f27f4db59c558f66bdf838b664c1634a357ad37`.

## Other scripts

| Script | Purpose |
|---|---|
| `run_twostep.py` | two-step attack over all classes of a given x-length (settings in its docstring) |
| `ak_link.py` | checks that x -> xy, y -> y maps R(n,1,1) to AK(n) (no data needed) |
| `whitehead.py` | rank-2 Whitehead/Nielsen search for minimal forms of cyclic words |
| `acsearch.py` | best-first AC search modulo Aut(F2) (Whitehead reduction); reaching a primitive relator proves AC-triviality |
| `bounded_ac.py` | exhaustive AC search under a total cyclic-length cap, including arbitrary conjugate products and optional basis changes |
| `verify_question_quotients.py` | verifies the finite quotient obstructions in Section 9 of the Proof Track draft |
| `run_acsearch_k3.py` | runs `acsearch.py` on the canonical representative of every k=3 sigma-orbit |
| `export_acsearch_paths.py` | writes acsearch paths, with every automorphism used, for given R(n,a,b) |
| `verify_acsearch_paths.py` | independent replay of those paths (shares no code with `acsearch.py`) |
| `inspect_solved.py` | direct and one-product reductions for solved problems labelled other |
| `inspect_length_barriers.py` | two-product audit, weighted overlaps, and blocked Whitehead minima |
| `verify_solved_coverage.py` | replays the paths and checks that they cover the remaining solved other problems |
| `cpp/acs2.cpp` | C++ best-first AC search modulo Aut(F2); terminal states: short pair, primitive, MS(1,w), or a BS(m,m+1) relator with the other relator in a proved class (`cpp/solved_classes.txt`), or the exact power-quotient test. Build: `g++ -O2 -std=c++17 -o code/cpp/acs2 code/cpp/acs2.cpp` |
| `cpp/sweep_chunk.sh` | runs `acs2` on a range of `cpp/targets_unsolved.txt`, four at a time |
| [stable_ac_gpu](stable_ac_gpu/POOL.md) | search all scored ordinary AC instances for shorter ordered move sequences, certify short minima, and compare verified paths with public records |
| `barrier_stats.py` | counts blocked pairs (every Whitehead minimum needs a length increase) among solved and unsolved problems |

## Modules

| Module | Contents |
|---|---|
| `common.py` | word utilities, signed permutations, MS / AK recognition |
| `bs.py` | Britton reduction and cyclic reduction in BS(n, n+1) |
| `lattice.py` | the y-exponent lattice, Hermite normal form, class keys |
| `twostep.py` | free-by-cyclic fibre data and the twisted-conjugacy search |
| `abelian_pair.py` | basis-change key for pairs with unimodular exponent-sum matrices |
| `torus_quotient.py` | cyclic signatures and exact primitive-target test in torus-knot quotients |
