"""Continue the solved-pool audit and check barriers to non-increasing products.

Usage: python3 -I code/inspect_length_barriers.py DATA_DIR
Use the same frozen pool.json as inspect_solved.py.
"""
from collections import Counter, deque
from difflib import SequenceMatcher
from functools import lru_cache
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import inspect_solved as endpoints  # noqa: E402
from common import cmin, cyc_red, cyclic_forms, winv  # noqa: E402


def pair(a, b):
    return tuple(sorted((cmin(a), cmin(b))))


def length(words):
    return sum(map(len, words))


@lru_cache(maxsize=100_000)
def overlap(a, b):
    """Longest shared cyclic segment, allowing reversal of a word's orientation."""
    return min(len(a), len(b), max(
        SequenceMatcher(None, a + a, v + v, autojunk=False).find_longest_match().size
        for v in (b, winv(b))
    ))


def product_gap(words):
    return min(map(len, words)) - 2 * overlap(*words)


def letter_counts(word):
    return word.count('x') + word.count('X'), word.count('y') + word.count('Y')


def blocked_for_all_weights(a, b):
    """Test whether every positive weighting of x and y forbids a non-increasing product."""
    counts = (letter_counts(a), letter_counts(b))
    shared_counts = {(0, 0)}
    limit = min(len(a), len(b))
    doubled_a = a + a
    for v in (b, winv(b)):
        doubled_v = v + v
        for i in range(len(a)):
            for j in range(len(v)):
                k = 0
                while k < limit and doubled_a[i + k] == doubled_v[j + k]:
                    k += 1
                if k:
                    shared_counts.add(letter_counts(doubled_a[i:i + k]))
    for shared in shared_counts:
        for relator in counts:
            dx, dy = (2 * s - r for s, r in zip(shared, relator))
            if dx > 0 or dy > 0 or dx == dy == 0:
                return False
    return True


@lru_cache(maxsize=50_000)
def forms(w):
    return tuple(sorted(set(cyclic_forms(w))))


@lru_cache(maxsize=60_000)
def products(a, b, cap=None):
    """Products of signed cyclic forms within the cap, at least the current length."""
    total = len(a) + len(b)
    if cap is None:
        cap = total
    if product_gap((a, b)) > cap - total:
        return ()
    successors = set()
    seen = set()
    for u in forms(a):
        for v in forms(b):
            w = cyc_red(u + v)
            if not w or len(w) + min(len(a), len(b)) > cap:
                continue
            w = cmin(w)
            if w in seen:
                continue
            seen.add(w)
            if len(w) + len(b) <= cap:
                successors.add(pair(w, b))
            if len(w) + len(a) <= cap:
                successors.add(pair(a, w))
    return tuple(sorted(successors))


def apply(m, words):
    return pair(*(endpoints.act(m, w) for w in words))


@lru_cache(maxsize=50_000)
def signed_pair(a, b):
    return min(apply(m, (a, b)) for m in endpoints.SIGNED)


def minimize(words):
    while True:
        for m in endpoints.NIELSEN:
            q = apply(m, words)
            if length(q) < length(words):
                words = q
                break
        else:
            return words


def blocked_plateau(words):
    """Return all signed minima if none admits a non-increasing product."""
    base = signed_pair(*minimize(words))
    if product_gap(base) <= 0:
        return None, 'product at minimum'
    seen = {base}
    queue = deque([base])
    while queue:
        p = queue.popleft()
        for m in endpoints.NIELSEN:
            q = apply(m, p)
            if length(q) != length(base):
                continue
            q = signed_pair(*q)
            if q not in seen:
                if product_gap(q) <= 0:
                    return None, 'length-neutral basis change opens a product'
                seen.add(q)
                queue.append(q)
    return seen, 'entire minimum plateau blocked'


def prefer_x_length_one(reasons):
    first = None
    for reason in reasons:
        if reason == 'k=1':
            return reason
        first = first or reason
    return first


def reduction_rounds(rows):
    """Classify solved rows by the first applicable non-increasing reduction."""
    known_orbits = endpoints.solved_orbits()

    @lru_cache(maxsize=100_000)
    def terminal(words):
        return endpoints.direct(*words, known_orbits)[0]

    @lru_cache(maxsize=100_000)
    def one_more(words):
        return prefer_x_length_one(terminal(q) for q in products(*words))

    for row in rows:
        words = pair(row['r0'], row['r1'])
        if reason := terminal(words):
            yield row, 'direct', reason
        elif reason := endpoints.one_product(*words, known_orbits):
            yield row, 'one product', reason
        elif reason := one_more(words):
            yield row, 'additional one product', reason
        elif reason := prefer_x_length_one(one_more(q) for q in products(*words)):
            yield row, 'two products', reason
        else:
            yield row, 'remaining', None


def verify_length_examples(rows):
    """Replay the six examples and exhaust the cap-16 graph for ac-01359."""
    source = {r['id']: pair(r['r0'], r['r1']) for r in rows}
    expected = {'ac-00041': 15, 'ac-01860': 15, 'ac-05402': 15,
                'ac-07932': 15, 'ac-01359': 17, 'ac-00264': 17}
    archive = Path(__file__).resolve().parents[1] / 'results/2026-11-27_length-barrier-paths.txt'
    start_by_id = {}
    for block in archive.read_text().strip().split('\n\n'):
        problem_id, *lines = block.splitlines()
        if not problem_id.startswith('ac-'):
            continue
        assert problem_id in expected and problem_id not in start_by_id
        input_line, *moves, end, recorded_peak = lines
        words = source[problem_id]
        assert input_line.split() == ['Input:', *words]
        peak = None
        for line in moves:
            op, *args = line.split()
            if op == 'Start:':
                assert list(words) == args and peak is None
                start_by_id[problem_id] = words
                peak = length(words)
                continue
            if op == 'A':
                x, y, s, t = args
                basis = endpoints.letter_map(x, y)
                assert basis in endpoints.NIELSEN or (x, y) == ('x', 'y')
                words = apply(basis, words)
            else:
                assert op == 'M' and peak is not None
                i, a, b, s, t = args
                assert i in ('1', '2') and (cmin(a), cmin(b)) == words
                words = pair(cyc_red(a + b), words[2 - int(i)])
            signed = endpoints.letter_map(s, t)
            assert signed in endpoints.SIGNED
            words = apply(signed, words)
            if peak is not None:
                peak = max(peak, length(words))
        assert end.split() == ['End:', *words] and min(map(len, words)) == 1
        assert recorded_peak == f'Peak from Start: {peak}' and peak == expected[problem_id]
    assert start_by_id.keys() == expected.keys()

    cap = 16
    base = signed_pair(*start_by_id['ac-01359'])
    seen = {base}
    queue = deque([base])
    while queue:
        words = queue.popleft()
        assert min(map(len, words)) > 1
        assert length(words) + min(map(len, words)) + 2 > cap  # no disjoint-axis product
        adjacent = [apply(m, words) for m in endpoints.NIELSEN]
        adjacent.extend(products(*words, cap=cap))
        for q in adjacent:
            if length(q) <= cap:
                q = signed_pair(*q)
                if q not in seen:
                    seen.add(q)
                    queue.append(q)
    assert len(seen) == 5 and length(base) == 14
    print('Replayed six length-barrier paths. ac-01359 reaches five states at cap 16.')


def main(data):
    if not __debug__:
        raise RuntimeError('run this proof audit with assertions enabled')
    rows = endpoints.solved_other(data)
    rounds = Counter()
    solved = Counter()
    barriers = Counter()
    gaps = Counter()
    even_length = 0
    all_weights = 0
    raw_blocked = 0
    for row, stage, reason in reduction_rounds(rows):
        rounds[stage] += 1
        if stage == 'additional one product':
            solved[1, reason] += 1
        elif stage == 'two products':
            solved[2, reason] += 1
        if stage != 'remaining':
            continue
        p = pair(row['r0'], row['r1'])
        raw_blocked += product_gap(p) > 0
        minima, reason = blocked_plateau(p)
        barriers[reason] += 1
        if minima is not None:
            gaps[min(map(product_gap, minima))] += 1
            even_length += length(next(iter(minima))) % 2 == 0
            all_weights += all(blocked_for_all_weights(*q) for q in minima)
    print('Counts by reduction round:', dict(rounds))
    print('Additional hits by number of products and terminal test:', dict(sorted(solved.items())))
    print('No non-increasing product at the original representatives:', raw_blocked)
    print('After simultaneous Whitehead minimization:', dict(sorted(barriers.items())))
    print('First-product gaps on fully blocked minimum plateaus:', dict(sorted(gaps.items())))
    print('Even total length on fully blocked minimum plateaus:', even_length)
    print('Blocked for every positive weighting at every listed minimum:', all_weights)
    verify_length_examples(rows)


if __name__ == '__main__':
    main(sys.argv[1])
