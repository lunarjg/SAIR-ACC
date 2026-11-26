"""Two-step attack on a one-sided class of MS(n, w).

Step 1 (keep r0 = x^-1 y^n x y^-(n+1)): replace r1 by a representative
    r1 = x^{e_1} y^{a_1} ... x^{e_k} y^{a_k}   with  a_1 + ... + a_k = 0.
In terms of x_h = y^h x y^-h this is r1 = prod_i x_{h_i}^{e_i} (h_1 = 0, h_{i+1} = h_i + a_i).
If the lowest and the highest height each occur once, then G1 = F / <<r1>> is free-by-cyclic,
F_s x|_phi Z, with fibre basis x_lo .. x_{hi-1}, phi = conjugation by y (x_j -> x_{j+1}).

Step 2 (keep r1): r0 = x_0^-1 x_n y^-1.  For h in the fibre,
    h (g y^-1) h^-1 = h g psi(h)^-1 y^-1,   g = x_0^-1 x_n,  psi = phi^-1.
If g is twisted-conjugate to a power x_j^m, then r0 is conjugate in G1 to y^j (x^m y^-1) y^-j,
which is primitive in F(x, y); so the presentation, and the whole class, is AC-trivial.
The search below is a bounded best-first search, so "not found" proves nothing.
"""
import heapq
import itertools
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lattice import hnf, lattice, reduce_vec  # noqa: E402


def red(w):
    out = []
    for a in w:
        if out and out[-1] == -a:
            out.pop()
        else:
            out.append(a)
    return tuple(out)


def inv(w):
    return tuple(-a for a in reversed(w))


def apply(m, w):
    return red(tuple(c for a in w for c in m[a]))


def is_target(u):
    """Empty word or a power of a single fibre generator."""
    return len(u) == 0 or len(set(u)) == 1


def setup(es, av):
    """Fibre data for the representative (es, av); None if not of the free-by-cyclic shape."""
    h = [0]
    for a in av[:-1]:
        h.append(h[-1] + a)
    if sum(av) != 0:
        return None
    lo, hi = min(h), max(h)
    if lo == hi or h.count(lo) != 1 or h.count(hi) != 1:
        return None
    s = hi - lo
    letters = [(hh - lo, e) for hh, e in zip(h, es)]   # fibre letter j is the integer j+1

    def solve_for(idx, lets):
        p = [i for i, (j, _) in enumerate(lets) if j == idx][0]
        rot = lets[p:] + lets[:p]
        word = tuple((j + 1) * e for j, e in rot[1:])
        return inv(word) if rot[0][1] == 1 else word

    top = solve_for(s, letters)                              # x_s in the basis
    bot = solve_for(-1, [(j - 1, e) for j, e in letters])    # x_{-1} in the basis
    phi, psi = {}, {}
    for i in range(s):
        phi[i + 1] = (i + 2,) if i < s - 1 else top
        psi[i + 1] = (i,) if i > 0 else bot
    for k in list(phi):
        phi[-k] = inv(phi[k])
        psi[-k] = inv(psi[k])
    return dict(s=s, i0=-lo, phi=phi, psi=psi)


def xj(st, j):
    s = st['s']
    if 0 <= j < s:
        return (j + 1,)
    if j >= s:
        w = (s,)
        for _ in range(j - (s - 1)):
            w = apply(st['phi'], w)
        return w
    w = (1,)
    for _ in range(-j):
        w = apply(st['psi'], w)
    return w


def search(st, g, budget, maxlen=60):
    s, phi, psi = st['s'], st['phi'], st['psi']
    letters = list(range(1, s + 1)) + [-i for i in range(1, s + 1)]
    seen = {g}
    pq = [(len(g), g)]
    nodes = 0
    while pq and nodes < budget:
        _, u = heapq.heappop(pq)
        nodes += 1
        if is_target(u):
            return u
        for v in [red((l,) + u + inv(psi[l])) for l in letters] + [apply(phi, u), apply(psi, u)]:
            if len(v) <= maxlen and v not in seen:
                seen.add(v)
                heapq.heappush(pq, (len(v), v))
    return None


def reps_grid_k3(n, alpha, beta, T=2):
    """k=3 representatives x^-1 y^a x^-1 y^b x y^c with b = alpha + n t, c = beta + (n+1) u, a = -b-c."""
    for t, u in itertools.product(range(-T, T + 1), repeat=2):
        b = alpha + n * t
        c = beta + (n + 1) * u
        yield [-1, -1, 1], [-b - c, b, c]


def reps_box(n, es, av, B, maxreps=10):
    """Lattice-equivalent vectors with sum 0 and entries in [-B, B], smallest first."""
    H = hnf(lattice(n, es))
    key = tuple(reduce_vec(H, av))
    out = []
    for v in itertools.product(range(-B, B + 1), repeat=len(es) - 1):
        last = -sum(v)
        if abs(last) > B:
            continue
        w = list(v) + [last]
        if tuple(reduce_vec(H, w)) == key:
            out.append(w)
    out.sort(key=lambda w: (max(abs(x) for x in w), sum(abs(x) for x in w)))
    return [(list(es), w) for w in out[:maxreps]]


def attack(n, reps, budget, gmax):
    """Return the first representative (es, av) for which the twisted-conjugacy search succeeds."""
    for es, av in reps:
        st = setup(es, av)
        if not st:
            continue
        g = red(inv(xj(st, st['i0'])) + xj(st, st['i0'] + n))
        if len(g) > gmax:
            continue
        if search(st, g, budget) is not None:
            return es, av
    return None
