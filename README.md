# SAIR-ACC
Team workspace for the SAIR Andrews–Curtis Conjecture Challenge. We collect proofs, computations and AC move sequences for rank-2 balanced presentations (2 generators, 2 relators), produced with GPT, Claude and other tools, each labeled with its verification status.

- Challenge: https://competition.sair.foundation/competitions/acc (deadline: Nov 30, 2026 AoE)
- Official problems and verifier: https://github.com/SAIRcompetition/Andrews-Curtis

## How to add results
One result per file under `results/`. Start each file with:

- Author / date
- Tool: model name (e.g. Claude, GPT)
- Related problem: ac-xxxxx, or theorem number
- Status: unverified / checked by hand / passed verifier / submitted

Add a line for the new file to the index in `results/README.md`.

## Repository layout
- `results/`       write-ups of individual results (Markdown); `results/data/` holds frozen data they rely on
- `certificates/`  move sequences that pass the official verifier (submission.txt format)
- `code/`          analysis and search code (see `code/README.md`)
- `references/`    notes on papers
- `proof-track/`   Proof Track manuscript (LaTeX)

## Notes
- AI-generated proofs can look convincing and still be wrong. Only results
  marked "checked by hand" or "passed verifier" go into the manuscript.
- Proof Track submissions must cite others' work, so always record who
  produced each result.
- Keep this repository private until the deadline (Nov 30, 2026 AoE).
  Discovery Track scores only the shortest path, and submitted paths stay
  private until the challenge ends.

## Current results (2026-11-26)
See `results/README.md`. In short: on the Miller–Schupp part of the pool, a computable
invariant (the one-sided class of the second relator in BS(n, n+1)) separates solved from
unsolved problems exactly, and the largest unsolved block (159 problems) is AC-equivalent to
AK(3)–AK(10).
