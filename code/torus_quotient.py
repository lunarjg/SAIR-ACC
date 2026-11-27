"""Conjugacy and primitive targets after fixing a rank-two torus-knot relator."""
from collections import deque
from functools import lru_cache
from math import gcd
import re

from abelian_pair import exponent, power
from common import cmin, cyclic_forms, winv
from inspect_solved import NIELSEN, SIGNED, act, letter_map, minimize


@lru_cache(maxsize=10_000)
def torus_form(relator):
    """Find a basis taking the relator to a signed rotation of x^p y^-q."""
    w, maps = minimize(cmin(relator))
    todo = deque([(w, maps)])
    seen = {cmin(w)}
    while todo:
        w, maps = todo.popleft()
        for m in SIGNED:
            for form in cyclic_forms(act(m, w)):
                match = re.fullmatch(r'(x+)(Y+)', form)
                if match:
                    p, q = map(len, match.groups())
                    if p > q >= 2 and gcd(p, q) == 1:
                        return p, q, (*maps, m)
        for m in NIELSEN:
            v = cmin(act(m, w))
            if len(v) == len(w) and v not in seen:
                seen.add(v)
                todo.append((v, (*maps, m)))
    return None


def free_product_key(word, p, q):
    blocks = deque()
    orders = p, q
    for c in word:
        factor = int(c.lower() == 'y')
        e = 1 if c.islower() else -1
        if blocks and blocks[-1][0] == factor:
            e += blocks.pop()[1]
        e %= orders[factor]
        if e:
            blocks.append((factor, e))
    while len(blocks) > 1 and blocks[0][0] == blocks[-1][0]:
        factor, e = blocks.popleft()
        e = (e + blocks.pop()[1]) % orders[factor]
        if e:
            blocks.append((factor, e))
    blocks = tuple(blocks)
    return min((blocks[i:] + blocks[:i] for i in range(len(blocks))), default=())


def signature(fixed, other):
    """Quotient conjugacy key after orienting the other relator to degree +1."""
    if (info := torus_form(fixed)) is None:
        return None
    p, q, maps = info
    for m in maps:
        fixed, other = act(m, fixed), act(m, other)
    assert cmin(fixed) == cmin('x' * p + 'Y' * q)
    a, b = exponent(other)
    degree = q * a + p * b
    if abs(degree) != 1:
        raise ValueError('expected degree +/-1 for the other relator')
    return p, q, free_product_key(other if degree > 0 else winv(other), p, q)


def primitive(a, b):
    if not a:
        assert abs(b) == 1
        return power('y', b)
    if not b:
        assert abs(a) == 1
        return power('x', a)
    sign = 1 if a * b > 0 else -1
    if abs(a) >= abs(b):
        k = (abs(a) // abs(b)) * sign
        return act(letter_map('x', 'y' + power('x', k)), primitive(a - k * b, b))
    k = (abs(b) // abs(a)) * sign
    return act(letter_map('x' + power('y', k), 'y'), primitive(a, b - k * a))


def primitive_target(p, q, key):
    """Decide primitive-image conjugacy for the oriented degree-one class."""
    if len(key) < 2 or len(key) % 2:
        return None
    t = len(key) // 2
    for b in (t, -t):
        a, remainder = divmod(1 - p * b, q)
        if not remainder:
            w = primitive(a, b)
            if free_product_key(w, p, q) == key:
                return w
    return None
