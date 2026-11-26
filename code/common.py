"""Word utilities shared by the analysis scripts.

Words are strings over 'x', 'X', 'y', 'Y' (capital = inverse).
The official verifier encodes letters as 1 = x, -1 = x^-1, 2 = y, -2 = y^-1.
"""
import itertools
import re

INV = {'x': 'X', 'X': 'x', 'y': 'Y', 'Y': 'y'}
INT2CH = {1: 'x', -1: 'X', 2: 'y', -2: 'Y'}


def from_ints(word):
    return ''.join(INT2CH[a] for a in word)


def winv(w):
    return ''.join(INV[c] for c in reversed(w))


def red(w):
    out = []
    for c in w:
        if out and out[-1] == INV[c]:
            out.pop()
        else:
            out.append(c)
    return ''.join(out)


def cyc_red(w):
    w = red(w)
    while len(w) > 1 and w[0] == INV[w[-1]]:
        w = w[1:-1]
    return w


def cyclic_forms(w):
    """All cyclic rotations of w and of w^-1 (after cyclic reduction)."""
    w = cyc_red(w)
    for v in (w, winv(w)):
        for i in range(len(v)):
            yield v[i:] + v[:i]


def cmin(w):
    """Canonical representative of the cyclic word w up to rotation and inversion."""
    forms = list(cyclic_forms(w))
    return min(forms, key=lambda u: (len(u), u)) if forms else ''


def xexp(w):
    return w.count('x') - w.count('X')


def signed_perms():
    """The 8 automorphisms of F(x,y) that permute and/or invert the generators.
    Yields (key, map) with key = (swap, invert_x, invert_y)."""
    for swap, sx, sy in itertools.product((0, 1), repeat=3):
        m = {}
        for c in 'xXyY':
            d = {'x': 'y', 'X': 'Y', 'y': 'x', 'Y': 'X'}[c] if swap else c
            if d.lower() == 'x' and sx:
                d = INV[d]
            if d.lower() == 'y' and sy:
                d = INV[d]
            m[c] = d
        yield (swap, sx, sy), m


def apply_map(m, w):
    return ''.join(m[c] for c in w)


def sigma(w):
    """The automorphism x -> x, y -> y^-1."""
    return w.translate(str.maketrans('yY', 'Yy'))


def is_bs_relator(w, n):
    """Is w, as a cyclic word, x^-1 y^n x y^-(n+1) (relation x^-1 y^n x = y^(n+1))?"""
    pat = 'X' + 'y' * n + 'x' + 'Y' * (n + 1)
    return any(v == pat for v in cyclic_forms(w))


def bs_n(w):
    for v in cyclic_forms(w):
        m = re.fullmatch(r'X(y+)x(Y+)', v)
        if m and len(m.group(2)) == len(m.group(1)) + 1:
            return len(m.group(1))
    return None


def ms_normal_form(r0, r1):
    """If <x,y | r0, r1> is a Miller-Schupp presentation MS(n, w) up to a signed permutation
    of the generators and the order of the relators, return (n, w, perm_key, swapped) where,
    after the permutation, one relator is x^-1 y^n x y^-(n+1) and the other is conjugate to
    (x^-1 w)^(+-1) with w of x-exponent sum 0.  w is the shortlex-least such word."""
    for key, m in signed_perms():
        a, b = apply_map(m, r0), apply_map(m, r1)
        for swapped, (p, q) in enumerate(((a, b), (b, a))):
            n = bs_n(p)
            if not n:
                continue
            ws = [v[1:] for v in cyclic_forms(q) if v[0] == 'X' and xexp(v) == -1]
            if ws:
                return n, min(ws, key=lambda s: (len(s), s)), key, swapped
    return None


def ak_n(r0, r1):
    """If the presentation is AK(n) = <x,y | xyx = yxy, x^n = y^(n+1)> up to signed
    permutation of generators, rotation, inversion and relator order, return n."""
    braid = set(cyclic_forms('xyxYXY'))
    for _, m in signed_perms():
        a, b = apply_map(m, r0), apply_map(m, r1)
        for p, q in ((a, b), (b, a)):
            if cyc_red(p) in braid:
                for v in cyclic_forms(q):
                    mm = re.fullmatch(r'(x+)(Y+)', v)
                    if mm and len(mm.group(2)) == len(mm.group(1)) + 1:
                        return len(mm.group(1))
    return None
