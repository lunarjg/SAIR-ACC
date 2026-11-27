"""Run the two-step attack (twostep.py) over all one-sided classes with a given x-length k.

Settings used for results/2026-11-26_two-step-families.md:
  k=3:  python3 -I code/run_twostep.py data --k 3 --method grid --T 2 --budget 4000 --gmax 400
  k=5:  python3 -I code/run_twostep.py data --k 5 --method box  --B 8 --budget 2500 --gmax 300
(k=3 classes are merged with their sigma-partners; k=5 classes are not.)
Add --limit N for a quick smoke test.
"""
import argparse
import collections
import json
import os
import sys
from multiprocessing import Pool

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bs  # noqa: E402
import twostep as T  # noqa: E402
from lattice import hnf, lattice, reduce_vec  # noqa: E402

ARGS = None


def collect(rows, k):
    classes = {}
    for r in rows:
        if 'ms' not in r or r['ms']['k'] != k:
            continue
        n = r['ms']['n']
        if k == 3:
            _, _, es, av = r['ms']['orbit']
            key = (n, (-1, -1, 1), (0, av[1] % n, av[2] % (n + 1)))
        else:
            es, av = bs.pattern(bs.cyclic_reduce(n, bs.tokens('X' + r['ms']['w'])))
            rot = min(range(k), key=lambda i: es[i:] + es[:i])
            es, av = es[rot:] + es[:rot], av[rot:] + av[:rot]
            key = (n, tuple(es), tuple(reduce_vec(hnf(lattice(n, es)), av)))
        d = classes.setdefault(key, {'status': set(), 'count': 0})
        d['status'].add(r['status'])
        d['count'] += 1
    return classes


def job(item):
    (n, es, av), d = item
    if ARGS.method == 'grid':
        reps = T.reps_grid_k3(n, av[1], av[2], ARGS.T)
    else:
        reps = T.reps_box(n, list(es), list(av), ARGS.B)
    hit = T.attack(n, reps, ARGS.budget, ARGS.gmax)
    st = d['status']
    status = 'mixed' if len(st) > 1 else next(iter(st))
    return n, es, av, status, d['count'], hit


def init(args):
    global ARGS
    ARGS = args


def main():
    p = argparse.ArgumentParser()
    p.add_argument('data')
    p.add_argument('--k', type=int, default=3)
    p.add_argument('--method', choices=['grid', 'box'], default='grid')
    p.add_argument('--T', type=int, default=2)
    p.add_argument('--B', type=int, default=8)
    p.add_argument('--budget', type=int, default=4000)
    p.add_argument('--gmax', type=int, default=400)
    p.add_argument('--limit', type=int, default=0)
    p.add_argument('--workers', type=int, default=4)
    args = p.parse_args()
    if args.method == 'grid' and args.k != 3:
        p.error('--method grid only applies to k=3')
    rows = json.load(open(os.path.join(args.data, 'pool.json')))['rows']
    items = sorted(collect(rows, args.k).items())
    if args.limit:
        items = items[:args.limit]
    unit = 'sigma-orbits' if args.k == 3 else 'one-sided classes'
    print(f'k={args.k} {unit}={len(items)} method={args.method}', flush=True)
    out = collections.Counter()
    with Pool(args.workers, initializer=init, initargs=(args,)) as pool:
        for n, es, av, status, cnt, hit in pool.imap_unordered(job, items):
            out[(status, hit is not None)] += 1
            if hit:
                print(f'HIT {status:8s} n={n} class={es} {av} problems={cnt} rep={hit}', flush=True)
    print({f'{s}/{"hit" if h else "no hit"}': c for (s, h), c in sorted(out.items())}, flush=True)


if __name__ == '__main__':
    main()
