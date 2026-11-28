# Lean formalization

This project formalizes the fixed-relator lemma in Section 2 and the constructive
divisibility result in Theorem 4.6(i) of the [Proof Track draft](../proof-track/main.pdf).

- `SairAC/FixedRelator.lean` proves the quotient-conjugacy characterization and
  lifts a path that keeps one relator fixed to official `AC.Reachable`.
- `SairAC/Divisibility.lean` normalizes the short representative, proves the
  doubling calculation for each divisibility branch, and completes the path
  to `AC.standard 2`. It covers the classes obtained by inverting `y` and
  checks `R(12,3,10)` and `R(8,3,6)`. For `R(12,3,10)`, it also checks the
  intermediate relator `x^15 * y⁻¹`.

From this directory, use the toolchain in `lean-toolchain`.

```sh
lake build
lake env lean Audit.lean
```

`AC.lean` is the unmodified official statement module at
`a0fd6e6f52d82c93ccc06ab91d81e8fa3678256e`. Its SHA-256 is
`927ba318d26b06c312140117b2a4856373832ed2c043944f520ec7337bcfca1b`.
The toolchain and Mathlib revision match that commit. [Official statement][ac]

[ac]: https://github.com/SAIRcompetition/Andrews-Curtis/blob/a0fd6e6f52d82c93ccc06ab91d81e8fa3678256e/competition/tools/lean/AC.lean
