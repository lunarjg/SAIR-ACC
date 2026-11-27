# References

Notes on papers relevant to the rank-2 case. "Relevance" says how we use each one; theorem numbers
refer to `proof-track/main.tex`.

| Paper | What it shows | Relevance |
|---|---|---|
| Andrews, Curtis, *Free groups and handlebodies*, Proc. AMS 16 (1965) | the conjecture | — |
| Akbulut, Kirby (1985) | AK(n) = ⟨x,y \| xyx = yxy, xⁿ = y^(n+1)⟩ | AK(2) (solved) and AK(3)…AK(7) (unsolved) are recognized in the pool up to swapping/inverting generators, rotating, inverting and reordering relators (results/2026-11-26_pool-structure.md); 159 more unsolved problems are AC-equivalent to AK(3)…AK(10) (manuscript §6) |
| Burns, Macedońska, *Balanced presentations of the trivial group*, Bull. LMS 25 (1993) | survey | background |
| Miller, Schupp, *Some presentations of the trivial group* (1999), [PDF](https://www2.hcmuaf.edu.vn/data/file/Some%20presentations%20of%20the%20trivial%20group.pdf) | MS(n,w) = ⟨x,y \| x⁻¹yⁿx = y^(n+1), x = w⟩ presents the trivial group when w has x-exponent sum 0; no AC statement | about a third of the pool (3,363 of 10,115 problems) is MS(n,w) |
| Miasnikov, Myasnikov (2003), [arXiv:math/0304305](https://arxiv.org/abs/math/0304305) | total length ≤ 12: all AC-trivial | small cases done |
| Havas, Ramsay (2003), doi:10.1142/S0218196703001365 | length ≤ 13: AC-trivial or AC-equivalent to AK(3) | AK(3) is the minimal candidate |
| Lishak (2015), [arXiv:1504.00418](https://arxiv.org/abs/1504.00418) | 2-generator 2-relator trivial-group presentations whose number of relations needed grows faster than any tower of exponentials | bounded search cannot settle rank 2 |
| Bridson (2015), [arXiv:1504.04187](https://arxiv.org/abs/1504.04187) | tower-type lower bounds on AC-trivialisations, rank ≥ 4 | same phenomenon |
| Ivanov (2016), [arXiv:1606.08196](https://arxiv.org/abs/1606.08196) | AC is equivalent to its cyclic version | — |
| Panteleev, Ushakov (2016), [arXiv:1609.00325](https://arxiv.org/abs/1609.00325) | ACM-moves (= manuscript Lemma 2.1); automorphism moves may be used on AK(n); could not trivialize AK(n), n > 2 | Lemma 2.1 credited; prior art for the Aut(F)-invariance in Corollary 5.2, which the manuscript re-derives from MMS02 and Theorem 5.1 |
| Myasnikov, Myasnikov, Shpilrain, *On the Andrews–Curtis equivalence*, Contemp. Math. 296 (2002), [arXiv:math/0302080](https://arxiv.org/abs/math/0302080) | AK(n) is AC-equivalent to MS(n, y⁻¹x⁻¹yxy) | gives R(n,1,1) ~ AK(n) with manuscript Thm. 3.3 (Corollary 5.2); Thm. 5.1 alone gives it only up to an automorphism |
| Shehper et al. (2024/25), [arXiv:2408.15332](https://arxiv.org/abs/2408.15332) | v2 Thm. B: MS(1,w) AC-trivial (Thm. 2); MS(n, y⁻¹xyx⁻¹) AC-trivial for all n (Thm. 3); MS(n, y⁻ᵏx⁻¹yxy) all AC-equivalent to AK(n) (Thm. 6 + Prop. 5). v1 claimed AK(3) stably AC-trivial; v2 drops it after finding a misprint in MMS02 | overlaps: manuscript Thm. 3.5 for n = 1, Thm. 4.2, Corollary 5.2 (credited in the manuscript) |
| Lisitsa (2025), [arXiv:2501.18601](https://arxiv.org/abs/2501.18601) | re-proves stable AC-triviality of AK(3) with Prover9 | stable status of AK(3) unclear (pool lists it unsolved) |
| Fagan et al., *The Two-Hump Problem* (ICML 2026), [arXiv:2606.21611](https://arxiv.org/abs/2606.21611) | 213,946 presentations up to length 19; 550 unsolved MS presentations reduced to 261 classes | organizers' prior work; no BS/lattice invariant; cites AK(n) ~ MS(n, y⁻¹x⁻¹yxy) |
| Carreras (2026), [arXiv:2607.23611](https://arxiv.org/abs/2607.23611) | explicit certificates at length 14; MS(3, yx²y) and MS(3, y⁻¹x²y⁻¹) are AC-equivalent to AK(3) | at n = 3 they lie in the classes (2,3) and (1,1) respectively, which form the σ-orbit of R(3,1,1); so both are covered by MMS02 with Corollary 5.2 (manuscript §5) |

Competition pages: [overview](https://competition.sair.foundation/competitions/acc/overview),
[Tao's blog post](https://terrytao.wordpress.com/2026/09/11/sair-competition-andrew-curtis-challenge/).
