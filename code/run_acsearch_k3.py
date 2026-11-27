"""Run acsearch on the canonical representative of every k=3 sigma-orbit in the frozen class table.

Usage: python3 -I code/run_acsearch_k3.py results/data/ms_classes_2026-11-26.csv SLACK BUDGET [NMAX [STATUS]]
STATUS (solved or unsolved) restricts the run to orbits with that status.
Prints one line per orbit: n alpha beta status popped result.
"""
import collections
import csv
import os
import sys
from multiprocessing import Pool

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import acsearch as A  # noqa: E402


def orbits(path, nmax):
    st = collections.defaultdict(set)
    for r in csv.DictReader(open(path)):
        if r['k'] != '3' or int(r['n']) > nmax:
            continue
        n = int(r['n'])
        v = [int(t) for t in r['class_vector'].split()]
        a, b = v[1] % n, v[2] % (n + 1)
        key = (n,) + min((a, b), ((n - a) % n, (n + 1 - b) % (n + 1)))
        st[key].add(r['status'])
    return st


def job(args):
    (n, a, b), status, slack, budget = args
    r0 = A.parse('X' + 'y' * n + 'x' + 'Y' * (n + 1))
    r1 = A.parse('XX' + 'y' * a + 'x' + 'y' * b)
    L0 = len(r0) + len(r1)
    hit, seen, popped = A.search(r0, r1, maxlen=L0 + slack, budget=budget)
    res = 'TRIVIAL' if hit else 'none'
    path = ''
    if hit:
        path = ' | '.join(' '.join(A.show(w) for w in q) for q in A.trace(seen, hit))
    return f'{n} {a} {b} {"/".join(sorted(status))} L0={L0} popped={popped} {res} {path}'


if __name__ == '__main__':
    path, slack, budget = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    nmax = int(sys.argv[4]) if len(sys.argv) > 4 else 10
    want = sys.argv[5] if len(sys.argv) > 5 else None
    jobs = [(k, s, slack, budget) for k, s in sorted(orbits(path, nmax).items()) if want is None or s == {want}]
    with Pool(3) as pool:
        for line in pool.imap(job, jobs):
            print(line, flush=True)
