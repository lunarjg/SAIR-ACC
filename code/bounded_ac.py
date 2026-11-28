"""Exhaustive rank-two AC search under a cap on total cyclic length."""

import argparse
from collections import deque
from functools import lru_cache
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from acsearch import SIGNED, apply, canon_word, cyc, inv, mk, parse, show


LETTERS = (1, -1, 2, -2)
RIGHT_NIELSEN = (
    mk((1, 2), (2,)),
    mk((1, -2), (2,)),
    mk((1,), (2, 1)),
    mk((1,), (2, -1)),
)


@lru_cache(maxsize=100_000)
def cyclic_pair(words, basis_changes):
    maps = SIGNED if basis_changes else SIGNED[:1]
    return min(tuple(sorted(canon_word(apply(m, w)) for w in words)) for m in maps)


@lru_cache(maxsize=20_000)
def rotations(w):
    return tuple(sorted({w[i:] + w[:i] for i in range(len(w))}))


def bridges(length, prefix=()):
    if length == 0:
        yield prefix
    else:
        for letter in LETTERS:
            if not prefix or prefix[-1] != -letter:
                yield from bridges(length - 1, prefix + (letter,))


def successors(pair, cap, basis_changes):
    if basis_changes:
        for m in RIGHT_NIELSEN:
            raw = tuple(apply(m, w) for w in pair)
            if sum(map(len, raw)) <= cap:
                yield cyclic_pair(raw, True), f"basis x -> {show(m[1])}, y -> {show(m[2])}"

    total = sum(map(len, pair))
    for i, a in enumerate(pair):
        b = pair[1 - i]
        max_bridge = (cap - total - len(b)) // 2
        donor_forms = sorted(set(rotations(b) + rotations(inv(b))))
        products = {}
        for u in rotations(a):
            for v in donor_forms:
                w = cyc(u + v)
                if len(w) + len(b) <= cap:
                    products.setdefault(canon_word(w), (u, v, ()))
        for size in range(1, max_bridge + 1):
            for h in bridges(size):
                for u in rotations(a):
                    if u[-1] == -h[0] or u[0] == h[0]:
                        continue
                    for v in donor_forms:
                        if v[0] == -h[-1] or v[-1] == h[-1]:
                            continue
                        w = canon_word(u + h + v + inv(h))
                        products.setdefault(w, (u, v, h))
        for w, (u, v, h) in products.items():
            raw = tuple(sorted((w, b)))
            yield cyclic_pair(raw, basis_changes), (
                f"replace {show(u)} by its product with {show(h + v + inv(h))}"
            )


def search(words, cap, basis_changes=False):
    start = cyclic_pair(tuple(cyc(w) for w in words), basis_changes)
    if sum(map(len, start)) > cap:
        raise ValueError("the starting pair exceeds the cap")
    a, b = start
    ax, ay = a.count(1) - a.count(-1), a.count(2) - a.count(-2)
    bx, by = b.count(1) - b.count(-1), b.count(2) - b.count(-2)
    if abs(ax * by - bx * ay) != 1:
        raise ValueError("the exponent-sum matrix must be unimodular")

    previous = {start: None}
    queue = deque([start])
    while queue:
        pair = queue.popleft()
        if min(map(len, pair)) == 1:
            path = []
            while previous[pair] is not None:
                parent, step = previous[pair]
                path.append((step, pair))
                pair = parent
            return start, path[::-1], len(previous)
        for next_pair, step in successors(pair, cap, basis_changes):
            if next_pair not in previous:
                previous[next_pair] = (pair, step)
                queue.append(next_pair)
    return start, None, len(previous)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("r0", type=parse)
    parser.add_argument("r1", type=parse)
    parser.add_argument("cap", type=int)
    parser.add_argument("--basis-changes", action="store_true")
    args = parser.parse_args()
    start, path, states = search((args.r0, args.r1), args.cap, args.basis_changes)
    print("start", *(show(w) for w in start))
    print("cap", args.cap, "states", states)
    if path is None:
        print("Exhausted the component without reaching a generator.")
        return
    for step, pair in path:
        print(step, "->", *(show(w) for w in pair))
    print("Reached a generator.")


if __name__ == "__main__":
    main()
