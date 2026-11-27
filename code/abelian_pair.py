"""Rank-two AC proof checks using a unimodular exponent matrix."""
from functools import lru_cache

from common import cmin
from inspect_solved import SIGNED, act, letter_map


def exponent(word):
    return word.count('x') - word.count('X'), word.count('y') - word.count('Y')


def power(letter, n):
    return letter * n if n >= 0 else letter.upper() * -n


def apply(images, pair):
    return tuple(act(images, w) for w in pair)


def cyclic_pair(pair):
    return tuple(sorted(cmin(w) for w in pair))


def quotient(a, b):
    return abs(a) // abs(b) * (1 if a * b > 0 else -1)


@lru_cache(maxsize=100_000)
def basis_key(pair):
    """Exact key up to common automorphism and independent cyclic relator choices."""
    a, c = exponent(pair[0])
    b, d = exponent(pair[1])
    if abs(a * d - b * c) != 1:
        raise ValueError('the exponent-sum matrix must be unimodular')
    while a and c:
        if abs(a) >= abs(c):
            images = letter_map('x', 'y' + power('x', -quotient(a, c)))
        else:
            images = letter_map('x' + power('y', -quotient(c, a)), 'y')
        pair = apply(images, pair)
        a, c = exponent(pair[0])
    if a == 0:
        pair = apply(letter_map('y', 'x'), pair)
    if exponent(pair[0])[0] < 0:
        pair = apply(letter_map('X', 'y'), pair)
    b, d = exponent(pair[1])
    pair = apply(letter_map('x', ('y' if d > 0 else 'Y') + power('x', -b * d)), pair)
    assert tuple(map(exponent, pair)) == ((1, 0), (0, 1))
    return min(cyclic_pair(apply(m, pair)) for m in SIGNED)
