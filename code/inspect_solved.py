"""Audit the solved presentations outside the standard Miller--Schupp and AK types.

Usage: python3 -I code/inspect_solved.py DATA_DIR
First build DATA_DIR/pool.json using 01_build_pool.py and the frozen inputs.
"""
import collections
import csv
import importlib
import json
from fractions import Fraction
from functools import lru_cache
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import bs_n, cmin, cyc_red, cyclic_forms, sigma, signed_perms, winv, xexp  # noqa: E402

invariant = importlib.import_module('02_ms_classes').invariant


def letter_map(x, y):
    return {'x': x, 'X': winv(x), 'y': y, 'Y': winv(y)}


NIELSEN = tuple(letter_map(x, y) for x, y in [('xy', 'y'), ('xY', 'y'), ('x', 'yx'), ('x', 'yX')])
SIGNED = tuple(m for _, m in signed_perms())
PRODUCT_PRIORITY = {
    reason: i
    for i, reason in enumerate(('k=1', 'original k=3 families', 'divisibility criteria',
                                'path in a solved MS orbit', 'power quotient'))
}


def act(m, w):
    return cyc_red(''.join(m[c] for c in w))


@lru_cache(maxsize=100_000)
def minimize(w):
    maps = []
    while True:
        for m in NIELSEN:
            v = act(m, w)
            if len(v) < len(w):
                w = v
                maps.append(m)
                break
        else:
            return w, tuple(maps)


def short_pair(a, b):
    while True:
        if len(a) + len(b) <= 12:
            return True
        for m in NIELSEN:
            u, v = act(m, a), act(m, b)
            if len(u) + len(v) < len(a) + len(b):
                a, b = u, v
                break
        else:
            return False


@lru_cache(maxsize=100_000)
def standard_form(w):
    """Recognize a primitive, BS(n,n+1), or power-conjugacy relator after a basis change."""
    w, maps = minimize(w)
    if len(w) == 1:
        return 'primitive', 0, maps
    if len(w) < 5 or len(w) % 2 == 0:
        return None
    for m in SIGNED:
        v = act(m, w)
        n = bs_n(v)
        if n is not None:
            return 'BS', n, (*maps, m)
        for c in cyclic_forms(v):
            match = re.fullmatch(r'XX(y+)x(Y+)', c)
            if match and len(match[1]) == len(match[2]) >= 2:
                return 'power', len(match[1]), (*maps, m)
    return None


def dyadic_length(w, d):
    """Twisted cyclic syllable length in <x,y | y^d x y^-d = x^2>."""
    factors = collections.deque()
    height = 0
    for letter in w:
        if letter in 'yY':
            height += 1 if letter == 'y' else -1
            continue
        q, r = divmod(height, d)
        e = (1 if letter == 'x' else -1) * Fraction(2)**q
        if factors and factors[-1][0] == r:
            e += factors.pop()[1]
        if e:
            factors.append((r, e))
    assert abs(height) == 1
    while len(factors) > 1 and (factors[0][0] + height) % d == factors[-1][0]:
        r, e = factors.popleft()
        q, r = divmod(r + height, d)
        e = e * Fraction(2)**q + factors.pop()[1]
        if e:
            factors.append((r, e))
    return len(factors)


def orbit(n, w):
    return min(invariant(n, w)[0], invariant(n, sigma(w))[0])


def ms_reason(key, known_orbits):
    n, k, _, residues = key
    if k == 1:
        return 'k=1'
    if k == 3:
        a, b = residues[1:]
        pairs = ((a, b), (n-a, n+1-b))
        if (1, n) in pairs or (n//2, (n+1)//2) in pairs:
            return 'original k=3 families'
        for a, b in pairs:
            if a+b == n+1 and (n % a == 0 or (n+1) % a == 0):
                return 'divisibility criteria'
            if n % 2 == 0 and a == n//2 and (a % b == 0 or (a+1) % b == 0):
                return 'divisibility criteria'
            if n % 2 == 1 and b == (n+1)//2 and (b % a == 0 or (b-1) % a == 0):
                return 'divisibility criteria'
    if key in known_orbits:
        return 'path in a solved MS orbit'
    return None


def quotient_reason(info, other, known_orbits):
    kind, d, maps = info
    if kind == 'primitive':
        return 'primitive'
    for m in maps:
        other = act(m, other)
    if kind == 'power':
        return 'power quotient' if dyadic_length(other, d) <= 1 else None
    w = next(r[1:] for r in cyclic_forms(other) if r[0] == 'X' and xexp(r) == -1)
    return ms_reason(orbit(d, w), known_orbits)


def direct(a, b, known_orbits):
    infos = [(v, standard_form(u)) for u, v in ((a, b), (b, a))]
    if any(k and k[0] == 'primitive' for _, k in infos):
        return 'primitive', False
    if short_pair(a, b):
        return 'short pair', False
    power = any(k and k[0] == 'power' for _, k in infos)
    for kind in ('BS', 'power'):
        for word, info in infos:
            if info and info[0] == kind and (reason := quotient_reason(info, word, known_orbits)):
                return reason, kind == 'power'
    return None, power


def one_product(a, b, known_orbits):
    best = None
    seen = set()
    for u in set(cyclic_forms(a)):
        for v in set(cyclic_forms(b)):
            w = cyc_red(u + v)
            if not w or len(w) > max(len(a), len(b)):
                continue
            w = cmin(w)
            if w in seen:
                continue
            seen.add(w)
            info = standard_form(w)
            if not info:
                continue
            if info[0] == 'primitive':
                return 'primitive'
            for fixed, changed in ((a, b), (b, a)):
                if len(w) <= len(changed) and (reason := quotient_reason(info, fixed, known_orbits)):
                    if best is None or PRODUCT_PRIORITY[reason] < PRODUCT_PRIORITY[best]:
                        best = reason
    return best


def solved_orbits():
    csv_path = Path(__file__).resolve().parents[1] / 'results/data/ms_classes_2026-11-26.csv'
    with csv_path.open(newline='') as table:
        return {
            (int(r['n']), int(r['k']), tuple(map(int, r['orbit_e_pattern'].split())),
             tuple(map(int, r['orbit_vector'].split())))
            for r in csv.DictReader(table) if r['status'] == 'solved'
        }


def solved_other(data):
    rows = json.loads((Path(data) / 'pool.json').read_text())['rows']
    return [r for r in rows if r['status'] == 'solved' and r['type'][0] == 'other']


def main(data):
    known_orbits = solved_orbits()
    rows = solved_other(data)
    immediate = collections.Counter()
    reduced = collections.Counter()
    example = {}
    in_power = 0
    for row in rows:
        a, b = (cmin(row[key]) for key in ('r0', 'r1'))
        reason, power = direct(a, b, known_orbits)
        in_power += power
        if reason:
            immediate[reason] += 1
        elif reason := one_product(a, b, known_orbits):
            reduced[reason] += 1
            example.setdefault(reason, row['id'])
    print('Solved other presentations:', len(rows))
    print('Direct:', dict(sorted(immediate.items())))
    print('Power quotients among cases not covered by the preceding direct tests:', in_power)
    print('One non-increasing product:', dict(sorted(reduced.items())))
    print('Example IDs after one product:', dict(sorted(example.items())))
    print('Not covered:', len(rows) - sum(immediate.values()) - sum(reduced.values()))


if __name__ == '__main__':
    main(sys.argv[1])
