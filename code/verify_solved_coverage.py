"""Verify the saved rank-two paths and their coverage of the frozen solved pool.

Usage: python3 -I code/verify_solved_coverage.py DATA_DIR
Use the frozen pool.json from the solved-pool audits.
"""
import gzip
import json
from collections import Counter
from functools import lru_cache
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from abelian_pair import apply, basis_key, cyclic_pair  # noqa: E402
from common import cmin, cyc_red  # noqa: E402
from inspect_length_barriers import reduction_rounds  # noqa: E402
from inspect_solved import NIELSEN, SIGNED, act, letter_map, standard_form  # noqa: E402
from torus_quotient import primitive_target, signature  # noqa: E402


def signed_key(pair):
    return min(cyclic_pair(apply(m, pair)) for m in SIGNED)


@lru_cache(maxsize=150_000)
def minimize_pair(pair):
    while True:
        for m in NIELSEN:
            candidate = apply(m, pair)
            if sum(map(len, candidate)) < sum(map(len, pair)):
                pair = candidate
                break
        else:
            return signed_key(pair)


def check_endpoint(label, pair):
    for i, w in enumerate(pair):
        if (form := standard_form(w)) is None:
            continue
        if label == 'primitive' and form[0] == 'primitive':
            return True
        if label == 'BS12' and form[:2] == ('BS', 1):
            other = pair[1-i]
            for m in form[2]:
                other = act(m, other)
            if abs(other.count('x') - other.count('X')) == 1:
                return True
    return False


def verify(pool, archive):
    by_id = {r['id']: r for r in pool}
    bases = {}
    members = set()
    for representative, names in archive['groups'].items():
        assert names and representative in names
        group = set(names)
        assert len(group) == len(names) and not group & members
        assert group <= by_id.keys()
        members.update(group)
        normalized = {minimize_pair(cyclic_pair((by_id[i]['r0'], by_id[i]['r1']))) for i in names}
        assert len(normalized) == 1
        bases[representative] = normalized.pop()
    proved = set()
    states = set()
    terminals = Counter()
    for root, (start, steps, label) in archive['paths'].items():
        pair = tuple(start)
        assert pair == bases[root]
        states.add(pair)
        for op, a, b, u, v in steps:
            if op in ('W', 'V'):
                m = letter_map(a, b)
                assert m in NIELSEN
                raw = apply(m, pair)
                next_pair = minimize_pair(raw) if op == 'W' else signed_key(raw)
            else:
                assert op in (0, 1) and (cmin(a), cmin(b)) == pair
                next_pair = minimize_pair(cyclic_pair((cyc_red(a + b), pair[op])))
            assert next_pair == (u, v)
            pair = next_pair
            states.add(pair)
        assert check_endpoint(label, pair)
        proved.add(root)
        terminals[label] += len(archive['groups'][root])

    pending = list(archive['gauge'])
    while pending:
        waiting = []
        for root, start, steps, anchor in pending:
            if tuple(anchor) not in states:
                waiting.append((root, start, steps, anchor))
                continue
            pair = tuple(start)
            assert basis_key(pair) == basis_key(bases[root])
            new_states = {pair, bases[root]}
            for keep, a, b, u, v in steps:
                assert keep in (0, 1)
                assert cmin(a) == cmin(pair[1-keep]) and cmin(b) == cmin(pair[keep])
                assert basis_key((cyc_red(a + b), pair[keep])) == basis_key((u, v))
                pair = (u, v)
                new_states.add(pair)
            assert basis_key(pair) == basis_key(tuple(anchor))
            states.update(new_states)
            proved.add(root)
        assert len(waiting) < len(pending), 'unproved anchor in saved gauge proofs'
        pending = waiting

    for root, target in archive['torus'].items():
        assert target in proved
        left = {k for u, v in (bases[root], bases[root][::-1]) if (k := signature(u, v))}
        right = {k for u, v in (bases[target], bases[target][::-1]) if (k := signature(u, v))}
        assert left & right
        proved.add(root)
    assert proved == bases.keys(), 'some archived representatives were not proved'
    return members, terminals


def verify_torus_example(pool):
    ids = {'ac-05823', 'ac-06073', 'ac-03433'}
    keys = []
    for row in pool:
        if row['id'] in ids:
            pair = minimize_pair(cyclic_pair((row['r0'], row['r1'])))
            keys.extend(k for u, v in (pair, pair[::-1]) if (k := signature(u, v)))
    assert len(keys) == len(ids) and len(set(keys)) == 1
    p, q, key = keys[0]
    x_residues = tuple(e for i, e in key if i == 0)
    expected = (1, 4, 2, 2, 4)
    assert (p, q) == (5, 2) and x_residues == expected
    assert primitive_target(p, q, key) is None


def main(data):
    if not __debug__:
        raise RuntimeError('run this proof verifier with assertions enabled')

    root = Path(__file__).resolve().parents[1]
    proof = root / 'results/2026-11-27_solved-coverage-paths.json.gz'
    pool = json.loads((Path(data) / 'pool.json').read_text())['rows']
    with gzip.open(proof, 'rt') as f:
        archive = json.load(f)
    solved = [r for r in pool if r['status'] == 'solved']
    assert Counter(r['type'][0] for r in solved) == {'MS': 1172, 'AK': 3, 'other': 6268}
    checked, counts = verify(solved, archive)
    assert len(checked) == 4390 and counts == {'primitive': 1331, 'BS12': 3047}
    verify_torus_example(pool)
    print(f'Archive: {len(checked):,} solved IDs across {len(archive["groups"]):,} representatives',
          flush=True)
    print('Direct terminal counts:', dict(counts), flush=True)

    other = [r for r in solved if r['type'][0] == 'other']
    remainder = set()
    stages = Counter()
    for row, stage, _ in reduction_rounds(other):
        stages[stage] += 1
        if stage == 'remaining':
            remainder.add(row['id'])
    assert checked == remainder, 'archive does not match the remaining solved other cases'
    assert stages == {'direct': 899, 'one product': 694, 'additional one product': 1,
                      'two products': 284, 'remaining': 4390}
    print('Non-increasing reductions:', {s: n for s, n in stages.items() if s != 'remaining'})
    print('Verified solved other IDs:', len(other))


if __name__ == '__main__':
    main(sys.argv[1])
