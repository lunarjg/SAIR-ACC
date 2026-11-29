"""Exact ordered ac-r2-v1 graph, with compact words for pool-wide searches."""

from collections import deque
from heapq import nlargest, nsmallest

from . import sair


TARGET = (b"x", b"y")
GENS = (b"x", b"X", b"y", b"Y")
INVERT = bytes.maketrans(b"xXyY", b"XxYy")
ENCODE = {number: ord(letter) for letter, number in sair.LETTERS.items()}
UNDO = (0, 1, 3, 2, 5, 4, 7, 6, 9, 8, 11, 10, 13, 12)


def pack(words):
    return tuple(bytes(ENCODE[g] for g in w) for w in words)


def product(a, b):
    """Both operands are reduced, so only the shared boundary can cancel."""
    limit = min(len(a), len(b))
    n = 0
    while n < limit and INVERT[a[-1 - n]] == b[n]:
        n += 1
    return a[:-n] + b[n:] if n else a + b


def conjugates(w):
    if not w:
        return (w,) * 4
    result = []
    for g in GENS:
        inv = g.translate(INVERT)
        left = w[0] == inv[0]
        right = w[-1] == g[0]
        middle = w[int(left):len(w) - int(right)]
        result.append((b"" if left else g) + middle + (b"" if right else inv))
    return result


def neighbors(state):
    """Successors in official move-ID order, with no length or symmetry pruning."""
    a, b = state
    ia, ib = a[::-1].translate(INVERT), b[::-1].translate(INVERT)
    return ((ia, b), (a, ib), (product(a, b), b), (product(a, ib), b),
            (a, product(b, a)), (a, product(b, ia)),
            *((w, b) for w in conjugates(a)), *((a, w) for w in conjugates(b)))


def reverse_table(radius=None, allowed=None):
    """BFS distance and one move toward the ordered target for each visited state."""
    if radius is None and allowed is None:
        raise ValueError("provide a finite set or a reverse radius")
    table = {TARGET: (0, -1)}
    todo = deque([TARGET])
    while todo:
        state = todo.popleft()
        depth = table[state][0]
        if radius is not None and depth == radius:
            break
        for move, after in enumerate(neighbors(state)):
            if after in table or (allowed is not None and after not in allowed):
                continue
            table[after] = (depth + 1, UNDO[move])
            todo.append(after)
    return table


def suffix(table, state):
    moves = []
    while state != TARGET:
        _, move = table[state]
        moves.append(move)
        state = neighbors(state)[move]
    return moves


def seed_table(paths, halo=1):
    """Ordered routes through seed paths, their signed renamings and nearby states."""
    core = {TARGET}
    for start, moves in paths:
        state = start
        for move in moves:
            core.add(state)
            state = neighbors(state)[move]
        if state != TARGET:
            raise ValueError("a seed trajectory misses the ordered target")
    # Transported edges remain ordinary AC edges. Add the states as literal
    # ordered pairs. All changes of terminal orientation cost numbered moves.
    allowed = set()
    for a in GENS:
        for b in GENS:
            if a.lower() == b.lower():
                continue
            names = bytes.maketrans(b"xXyY", a + a.swapcase() + b + b.swapcase())
            for x, y in core:
                pair = (x.translate(names), y.translate(names))
                allowed.add(pair)
                allowed.add(pair[::-1])
            state = (a, b)
            finish = [i for i, w in enumerate(state) if w.isupper()]
            if a.lower() == b"y":
                finish += [0, 2, 5, 2, 8]
            for move in finish:
                state = neighbors(state)[move]
                allowed.add(state)
            assert state == TARGET
    frontier = allowed.copy()
    for _ in range(halo):
        layer = set()
        for state in frontier:
            layer.update(s for s in neighbors(state) if s not in allowed)
        allowed.update(layer)
        frontier = layer
    return reverse_table(allowed=allowed)


def probe(start, exact, reverse_depth, routes, forward_depth):
    """A complete forward ball proves a lower bound. A seed-table join is an upper bound."""
    layer = [(start, ())]
    seen = {start}
    best = None
    for depth in range(forward_depth + 1):
        next_layer = []
        for state, prefix in layer:
            if state in exact:
                path = list(prefix) + suffix(exact, state)
                return path, len(path), "exact"
            if state in routes:
                length = depth + routes[state][0]
                if best is None or length < best[0]:
                    best = length, prefix, state
            if depth == forward_depth:
                continue
            for move, after in enumerate(neighbors(state)):
                if after not in seen:
                    seen.add(after)
                    next_layer.append((after, prefix + (move,)))
        layer = next_layer
    lower = reverse_depth + forward_depth + 1
    if best is None:
        return None, lower, None
    _, prefix, state = best
    return list(prefix) + suffix(routes, state), lower, "seed-join"


def beam(start, exact, reverse_depth, routes, width, steps, ceiling, lower,
         score=None, length_slots=0, word_cap=48, total_cap=64):
    """Bound forward expansions; an indexed suffix can have any affordable length."""
    best = None

    def consider(state, prefix):
        nonlocal best
        table = exact if state in exact else routes
        entry = table.get(state)
        if entry is not None:
            length = len(prefix) + entry[0]
            if length <= ceiling and (best is None or length < best[0]):
                best = (length, prefix, table, state)

    consider(start, b"")
    frontier = [(start, b"", 0.0)]
    seen = {start}
    for depth in range(1, steps + 1):
        # A parent outside the complete reverse ball needs >= radius+1 more moves.
        budget = ceiling if best is None else best[0] - 1
        if (best is not None and best[0] == lower) or depth + reverse_depth > budget:
            break
        groups = []
        parents = []
        for state, prefix, total_score in frontier:
            if state in exact:
                continue
            options = []
            distinct = {state}
            for number, after in enumerate(neighbors(state)):
                if after in distinct:
                    continue
                distinct.add(after)
                if after in seen:
                    continue
                if after in exact or after in routes:
                    consider(after, prefix + bytes([number]))
                a, b = after
                if max(len(a), len(b)) <= word_cap and len(a) + len(b) <= total_cap:
                    options.append((number, after))
            if options:
                parents.append((state, prefix, total_score))
                groups.append(options)
        if not parents or depth == steps:
            break
        scores = score([v[0] for v in parents], groups) if score is not None else None
        candidates = {}
        for i, ((_, prefix, total_score), options) in enumerate(zip(parents, groups)):
            for j, (number, state) in enumerate(options):
                rank = total_score + scores[i][j] if scores is not None else 0.0
                if state not in candidates or rank > candidates[state][0]:
                    candidates[state] = (rank, prefix, number)
        policy_slots = width - length_slots if score is not None else 0
        chosen = nlargest(policy_slots, candidates, key=lambda s: candidates[s][0])
        chosen_set = set(chosen)
        remaining = (s for s in candidates if s not in chosen_set)
        chosen.extend(nsmallest(width - len(chosen), remaining,
                                key=lambda s: (sum(map(len, s)), -candidates[s][0])))
        frontier = []
        for state in chosen:
            rank, prefix, number = candidates[state]
            frontier.append((state, prefix + bytes([number]), rank))
        seen.update(chosen)
    if best is None:
        return None
    _, prefix, table, state = best
    return list(prefix) + suffix(table, state)
