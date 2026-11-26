"""Check that R(n,1,1) = <x,y | x^-1 y^n x y^-(n+1), x^-2 y x y> maps to AK(n) under the
automorphism phi: x -> xy, y -> y.

  * phi(x^-2 y x y) is conjugate to the braid relator (xyx)^-1 (yxy)  (cyclic-word comparison);
  * in B3 = <x,y | xyx = yxy>, phi(r0) = x^n y^-(n+1)  (the second AK(n) relator).

Equality in B3 is tested exactly: B3 -> SL(2,Z), x -> [[1,1],[0,1]], y -> [[1,0],[-1,1]], has
central kernel <Delta^4>, and Delta^4 has exponent sum 12, so two words are equal in B3 iff they
have the same matrix and the same exponent sum.

Usage: python3 -I code/ak_link.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import cmin, red  # noqa: E402

PHI = {'x': 'xy', 'X': 'YX', 'y': 'y', 'Y': 'Y'}
MAT = {'x': ((1, 1), (0, 1)), 'X': ((1, -1), (0, 1)), 'y': ((1, 0), (-1, 1)), 'Y': ((1, 0), (1, 1))}


def mul(P, Q):
    return tuple(tuple(sum(P[i][k] * Q[k][j] for k in range(2)) for j in range(2)) for i in range(2))


def sl2(w):
    M = ((1, 0), (0, 1))
    for c in w:
        M = mul(M, MAT[c])
    return M


def esum(w):
    return sum(1 if c in 'xy' else -1 for c in w)


def b3_equal(u, v):
    return sl2(u) == sl2(v) and esum(u) == esum(v)


def main():
    r1 = 'XXyxy'
    p1 = red(''.join(PHI[c] for c in r1))
    ok1 = cmin(p1) == cmin('xyxYXY')
    print(f'phi(r1) = {p1}; conjugate to braid relator (up to inversion): {ok1}')
    for n in range(2, 16):
        r0 = 'X' + 'y' * n + 'x' + 'Y' * (n + 1)
        p0 = red(''.join(PHI[c] for c in r0))
        ak = 'x' * n + 'Y' * (n + 1)
        print(f'n={n:2d}: phi(r0) = {p0}  equals x^{n} y^-{n + 1} in B3: {b3_equal(p0, ak)}')


if __name__ == '__main__':
    main()
