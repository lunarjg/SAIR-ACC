"""Blocked pairs (length barriers) among solved and unsolved problems.

A pair is blocked if every simultaneous Whitehead minimum has a positive first-product gap, even
after length-preserving basis changes (inspect_length_barriers.blocked_plateau).
Usage: python3 -I code/barrier_stats.py DATA_DIR   (DATA_DIR/pool.json from 01_build_pool.py)
"""
import collections
import csv
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import cyc_red  # noqa: E402
import inspect_length_barriers as lb  # noqa: E402


def main(data):
    rows = json.loads((Path(data) / 'pool.json').read_text())['rows']
    table = Path(__file__).resolve().parents[1] / 'results/data/ms_classes_2026-11-26.csv'
    k_of = {r['id']: int(r['k']) for r in csv.DictReader(table.open(newline=''))}
    by_status, by_k = collections.defaultdict(collections.Counter), collections.defaultdict(collections.Counter)
    for r in rows:
        status = 'solved' if r['status'] == 'solved' else 'unsolved'
        p = lb.signed_pair(*lb.minimize(lb.pair(cyc_red(r['r0']), cyc_red(r['r1']))))
        blocked = lb.blocked_plateau(p)[0] is not None
        by_status[status][blocked] += 1
        if r['id'] in k_of:
            by_k[(status, min(k_of[r['id']], 7))][blocked] += 1
    for s, c in sorted(by_status.items()):
        print(f'{s}: blocked {c[True]} of {c[True] + c[False]}')
    for (s, k), c in sorted(by_k.items()):
        print(f'  Miller-Schupp {s}, k={k}{"+" if k == 7 else ""}: blocked {c[True]} of {c[True] + c[False]}')


if __name__ == '__main__':
    main(sys.argv[1])
