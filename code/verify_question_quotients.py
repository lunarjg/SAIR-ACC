"""Verify the finite quotient obstructions in the Proof Track Questions section."""

from math import comb, gcd, isqrt
from pathlib import Path
import csv


class PolynomialGroup:
    """(a, P) acts by translation on polynomials, with a scaling automorphism."""

    def __init__(self, prime, scale, degree):
        self.prime = prime
        self.scale = scale
        self.degree = degree
        self.period = next(j for j in range(1, prime) if pow(scale, j, prime) == 1)
        self.identity = (0, (0,) * (degree + 1), 0)
        self.stable = (0, self.identity[1], 1)

    def translate(self, coefficients, a):
        return tuple(sum(coefficients[k] * comb(k, j) * a**(k-j)
                         for k in range(j, self.degree + 1)) % self.prime
                     for j in range(self.degree + 1))

    def shift(self, a, coefficients, j):
        scale = pow(self.scale, j, self.prime)
        return (a * scale % self.prime,
                tuple(c * pow(scale, -i, self.prime) % self.prime
                      for i, c in enumerate(coefficients)))

    def mul(self, left, right):
        a, p, j = left
        b, q, k = right
        b, q = self.shift(b, q, j)
        q = self.translate(q, a)
        return ((a + b) % self.prime,
                tuple((u + v) % self.prime for u, v in zip(p, q)),
                (j + k) % self.period)

    def inv(self, element):
        a, p, j = element
        b, q = self.shift(-a, self.translate(p, -a), -j)
        return b, tuple(-c % self.prime for c in q), -j % self.period

    def power(self, element, exponent):
        if exponent < 0:
            return self.power(self.inv(element), -exponent)
        out = self.identity
        while exponent:
            if exponent % 2:
                out = self.mul(out, element)
            element = self.mul(element, element)
            exponent //= 2
        return out

    def word(self, letters, **images):
        out = self.identity
        for c in letters:
            g = images[c.lower()]
            out = self.mul(out, g if c.islower() else self.inv(g))
        return out

    def invariant(self, element, degree):
        a, poly, j = element
        assert j == degree % self.period
        scale = pow(self.scale, degree, self.prime)
        z = a * pow(scale - 1, -1, self.prime) % self.prime
        return sum(c * z**i for i, c in enumerate(poly)) % self.prime


# alpha, beta, field order, scale, and the coefficients of P in increasing order.
AK_WITNESSES = (
    (2, 3, 73, 31, (52, 65, 1)),
    (2, 5, 137, 109, (129, 92, 1)),
    (2, 7, 449, 311, (215, 402, 1)),
    (2, 9, 17377, 11796, (6084, 14062, 1)),
    (3, 2, 73, 33, (61, 10, 1)),
    (3, 4, 431, 187, (313, 385, 1)),
    (3, 5, 1223, 204, (785, 384, 1)),
    (3, 7, 313, 87, (143, 95, 1)),
    (3, 8, 15881, 10417, (10883, 3801, 1)),
    (3, 10, 1249, 455, (971, 693, 711, 576, 1)),
    (4, 5, 17, 5, (6, 3, 1)),
    (4, 7, 4159, 816, (4117, 2496, 1)),
    (5, 2, 137, 44, (38, 47, 1)),
    (5, 3, 1223, 6, (402, 841, 1)),
    (5, 4, 17, 7, (4, 16, 1)),
    (5, 6, 15959, 8955, (11341, 15681, 1)),
    (5, 7, 5657, 3687, (2941, 426, 1)),
    (5, 8, 1783, 1578, (794, 869, 1620, 1635, 1)),
    (5, 9, 41, 34, (19, 23, 1)),
    (6, 5, 15959, 8957, (11620, 280, 1)),
    (6, 7, 127, 15, (105, 101, 1)),
    (7, 2, 449, 231, (263, 49, 1)),
    (7, 3, 313, 18, (49, 220, 1)),
    (7, 4, 4159, 4001, (1622, 1665, 1)),
    (7, 5, 5657, 1990, (2516, 5233, 1)),
    (7, 6, 127, 17, (5, 28, 1)),
    (7, 8, 883, 599, (390, 595, 16, 274, 1)),
    (7, 9, 23, 21, (4, 15, 1)),
    (7, 10, 23, 15, (15, 4, 1)),
    (8, 3, 15881, 10722, (7083, 12082, 1)),
    (8, 7, 883, 171, (421, 385, 83, 613, 1)),
    (8, 9, 359, 339, (90, 163, 1)),
    (9, 2, 17377, 15431, (9400, 3317, 1)),
    (9, 4, 17, 6, (4, 16, 1)),
    (9, 7, 23, 11, (13, 10, 1)),
    (9, 8, 359, 341, (287, 198, 1)),
    (9, 10, 2729, 884, (1624, 1406, 1)),
)


def check_ak():
    covered = set()
    for alpha, beta, prime, scale, poly in AK_WITNESSES:
        assert all(prime % j for j in range(2, isqrt(prime) + 1))
        group = PolynomialGroup(prime, scale, len(poly) - 1)
        g = (1, poly, 0)
        g_c = (*group.shift(1, poly, alpha + beta), 0)
        g_a = (*group.shift(1, poly, alpha), 0)
        assert group.mul(g, g_c) == g_a
        assert group.power(g, prime) == group.identity
        possible = set()
        power = group.identity
        for i in range(prime):
            if group.invariant(group.mul(power, group.stable), 1) == 0:
                possible.add(i)
            power = group.mul(power, g)
        assert not any((i + 1) % prime in possible for i in possible)
        if (alpha, beta) == (2, 3):
            assert possible == {0, 15, 34}
        covered.add((alpha, beta))

    table = Path(__file__).resolve().parents[1] / "results/data/ms_classes_2026-11-26.csv"
    required = set()
    remaining_orbits = set()
    remaining_problems = 0
    outside_divisibility = {}
    with table.open(newline="") as source:
        for row in csv.DictReader(source):
            if row["k"] != "3":
                continue
            n = int(row["n"])
            _, a, b = map(int, row["class_vector"].split())
            if row["status"] == "unsolved":
                if min(a, b) > 1 and gcd(a, b) == 1:
                    required.add((a, b))
                orbit = tuple(map(int, row["orbit_vector"].split()[1:]))
                if orbit != (1, 1):
                    remaining_orbits.add((n, *orbit))
                    remaining_problems += 1
            for d, e in ((a, b), (n-a, n+1-b)):
                if d+e == n+1 and n % d and (n+1) % d:
                    assert n // d == 1
                    outside_divisibility.setdefault((n, d), set()).add(row["status"])
    assert covered == required and len(covered) == 37
    assert (len(remaining_orbits), remaining_problems) == (75, 365)
    assert len(outside_divisibility) == 13
    assert {pair for pair, status in outside_divisibility.items() if "solved" in status} == {
        (5, 4), (6, 4), (8, 6), (9, 6)
    }
    print("Akbulut–Kirby property excluded for all 37 observed coprime interior pairs.")
    print("Frozen counts checked for the remaining three-letter and off-divisibility classes.")


def check_diagonal():
    group = PolynomialGroup(23, 7, 8)
    g = (1, (4, 21, 19, 7, 0, 1, 1, 10, 1), 0)
    t = group.stable
    x = group.word("wtttwtt", w=g, t=t)
    u = group.word("TTWT", w=g, t=t)
    Y = group.word("uxx", u=u, x=x)
    assert group.word("xxuxuuuu", x=x, u=u) == group.identity
    assert group.power(g, 23) == group.identity
    assert group.power(Y, 506) == group.identity
    values = {group.invariant(group.mul(group.power(g, m), group.inv(t)), -1)
              for m in range(23)}
    assert values == {0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 11, 12, 15, 17, 19, 22}
    for a, value in ((4, 14), (5, 14), (8, 20)):
        w = group.power(Y, a - 1)
        q = group.mul(group.mul(group.mul(w, group.power(u, 2)), group.inv(w)), x)
        assert group.invariant(q, -1) == value and value not in values
    print("Fixed diagonal quotient obstructed at a = 4, 5, 8 modulo 506.")


def check_near_edge():
    prime = 41
    identity = (1, 0, 0, 1)
    A, B, D = (13, 0, 0, 19), (15, 1, 13, 31), (19, 4, 21, 1)

    def mul(*matrices):
        a, b, c, d = identity
        for x, y, z, w in matrices:
            a, b, c, d = ((a*x + b*z) % prime, (a*y + b*w) % prime,
                         (c*x + d*z) % prime, (c*y + d*w) % prime)
        return a, b, c, d

    def inv(m):
        a, b, c, d = m
        k = pow((a*d - b*c) % prime, -1, prime)
        return tuple(k * x % prime for x in (d, -b, -c, a))

    def power(m, k):
        if k < 0:
            return power(inv(m), -k)
        return mul(*[m] * k)

    def trace(m):
        return (m[0] + m[3]) % prime

    assert mul(D, A, inv(D)) == mul(inv(B), A)
    assert mul(D, B, inv(D)) == mul(inv(A), B, B)
    AB = mul(A, B)
    E, F = mul(AB, D), mul(A, D)
    G = mul(inv(D), F, D)
    assert all(power(m, 40) == identity for m in (A, AB, D, E, F, G))
    targets = {trace(mul(power(A, m), power(AB, m), inv(D))) for m in range(40)}
    assert targets == {6, 7, 8, 9, 12, 19, 22, 28}
    for d, value in enumerate((38, 37, 18, 26, 2, 5, 38), start=3):
        k, e = divmod(d, 2)
        v = mul(power(E, k), power(A, e), power(D, -k))
        v_plus = mul(power(F, k), power(B, e), power(D, -k))
        v_minus = mul(power(G, k), power(AB, e), power(D, -k))
        assert trace(mul(v, inv(v_plus), v_minus, inv(v), inv(D))) == value
        assert value not in targets
    print("Fixed near-edge quotient obstructed at d = 3 through 9 modulo 80.")


if __name__ == "__main__":
    check_ak()
    check_near_edge()
    check_diagonal()
