"""Step 2: one-sided classes of the Miller-Schupp problems.

For MS(n, w) with r0 = x^-1 y^n x y^-(n+1) fixed, r1 may be replaced by anything conjugate to
r1^(+-1) in BS(n, n+1) = F / <<r0>>.  The class of r1 = x^-1 w is described by the cyclic Britton
reduction of x^-1 w: its x-length k, its e-pattern, and its y-exponent vector modulo the lattice
in lattice.py.  'cls' is that one-sided class; 'orbit' merges it with the class of sigma(w)
(sigma: y -> y^-1), an automorphism that preserves AC-triviality but is not shown to preserve
the AC-class.

Usage: python3 -I code/02_ms_classes.py DATA_DIR
Writes DATA_DIR/pool.json (adds 'ms') and DATA_DIR/ms_classes.csv.
"""
import collections
import csv
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bs  # noqa: E402
from common import ms_normal_form, sigma  # noqa: E402
from lattice import class_key  # noqa: E402


def invariant(n, w):
    t = bs.cyclic_reduce(n, bs.tokens('X' + w))
    es, av = bs.pattern(t)
    return (n, len(es)) + class_key(n, es, av), t


def main(data):
    pool = json.load(open(os.path.join(data, 'pool.json')))
    rows = pool['rows']
    ms_rows = []
    for r in rows:
        if r['type'][0] != 'MS':
            continue
        n, w, perm, swapped = ms_normal_form(r['r0'], r['r1'])
        i1, t = invariant(n, w)
        i2, _ = invariant(n, sigma(w))
        orb = min(i1, i2)
        r['ms'] = dict(n=n, w=w, perm=list(perm), swapped=swapped, k=bs.xlen(t), cform=bs.show(t),
                       cls=[i1[0], i1[1], list(i1[2]), list(i1[3])],
                       orbit=[orb[0], orb[1], list(orb[2]), list(orb[3])])
        ms_rows.append(r)
    json.dump(pool, open(os.path.join(data, 'pool.json'), 'w'))

    print('cyclic x-length k of x^-1 w in BS(n,n+1):  (status, k): problems')
    tab = collections.Counter((r['status'], r['ms']['k']) for r in ms_rows)
    for k in sorted(tab):
        print(' ', k, tab[k])

    for field, name in (('cls', 'one-sided classes'), ('orbit', 'sigma-orbits')):
        cl = collections.defaultdict(list)
        for r in ms_rows:
            cl[json.dumps(r['ms'][field])].append(r)
        mixed = [k for k, v in cl.items() if len({x['status'] for x in v}) > 1]
        print(f'{name}: {len(cl)} | containing both solved and unsolved problems: {len(mixed)}')

    with open(os.path.join(data, 'ms_classes.csv'), 'w', newline='') as f:
        wr = csv.writer(f)
        wr.writerow(['id', 'status', 'best_moves', 'n', 'w', 'k', 'e_pattern', 'class_vector',
                     'orbit_e_pattern', 'orbit_vector', 'cyclic_form'])
        for r in ms_rows:
            m = r['ms']
            wr.writerow([r['id'], r['status'], r['best'] if r['best'] is not None else '', m['n'], m['w'], m['k'],
                         ' '.join(map(str, m['cls'][2])), ' '.join(map(str, m['cls'][3])),
                         ' '.join(map(str, m['orbit'][2])), ' '.join(map(str, m['orbit'][3])), m['cform']])


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'data')
