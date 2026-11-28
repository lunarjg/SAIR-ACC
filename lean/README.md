# Lean formalization

This project formalizes the fixed-relator lemma in Section 2 and the constructive
divisibility result in Theorem 4.6(i) of the [Proof Track draft](../proof-track/main.pdf).
It also covers the proof changes at `7b7972c` described below.

- `SairAC/FixedRelator.lean` proves the quotient-conjugacy characterization and
  lifts a path that keeps one relator fixed to official `AC.Reachable`.
- `SairAC/Divisibility.lean` normalizes the short representative, proves the
  doubling calculation for each divisibility branch, and completes the path
  to `AC.standard 2`. It covers the classes obtained by inverting `y` and
  checks `R(12,3,10)` and `R(8,3,6)`. For `R(12,3,10)`, it also checks the
  intermediate relator `x^15 * y⁻¹`.
- `SairAC/TorusEntry.lean` checks both torus-knot entries and proves the uniform
  Akbulut–Kirby property for positive pairs with `α = 1` or `β = 1`.
- `SairAC/TorusSymmetry.lean` checks the degrees in those entries and the
  preservation of primitive targets under exchanging generators or inverting
  the test word. This is the orientation step of the torus-knot test.
- `SairAC/DoubleBS.lean` identifies the Miller–Schupp word in the two-relator
  peak-bound proposition and directly proves that the group is trivial.
- `SairAC/Stable.lean` proves that the official stable reachability relation is
  an equivalence, using the isolated insertion and deletion moves in `AC.lean`.
- `SairAC/Diagonal.lean` checks the three-row reduction of `R(3a,a,2a)` and the
  identification of the cap-26 starting pair with the `a = 4` specialization.

From this directory, use the toolchain in `lean-toolchain`.

```sh
lake build
lake env lean Audit.lean
```

The bounded search counts can be replayed from the repository root. The first
run exhausts 261 states, the second reaches a generator, and the third exhausts
14 states. The word convention is `X = x⁻¹` and `Y = y⁻¹`.

```sh
python3 -I code/bounded_ac.py XyxxYY XXyyyxYYY 18 --basis-changes
python3 -I code/bounded_ac.py XyxxYY XXyyyyxYYYY 17 --basis-changes
python3 -I code/bounded_ac.py YYXYXXYXXYXX YYYYXXYXXyyyx 26 --basis-changes
```

`AC.lean` is the unmodified official statement module at
`a0fd6e6f52d82c93ccc06ab91d81e8fa3678256e`. Its SHA-256 is
`927ba318d26b06c312140117b2a4856373832ed2c043944f520ec7337bcfca1b`.
The toolchain and Mathlib revision match that commit. [Official statement][ac]

[ac]: https://github.com/SAIRcompetition/Andrews-Curtis/blob/a0fd6e6f52d82c93ccc06ab91d81e8fa3678256e/competition/tools/lean/AC.lean
