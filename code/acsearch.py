"""Best-first search for AC-trivialisations of rank-2 presentations, modulo Aut(F2).

States are unordered pairs of cyclic words (relators up to rotation and inversion, i.e. up to the
free AC-moves "conjugate" and "invert"). A step multiplies one relator by the other: for rotations a
of r_i and b of r_j^(+-1), r_i is replaced by the cyclic reduction of a*b.  After each step the pair is
reduced by Whitehead automorphisms of F(x, y) (greedy length reduction) and put in a canonical form
under the 8 signed permutations of the generators.

Soundness: AC-moves and automorphisms both preserve AC-triviality (Lemmas 2.1-2.2 of the
manuscript), so if the search reaches a pair containing a primitive word, the start presentation is
AC-trivial (Lemma 2.3).  The search does not produce the explicit AC-sequence; see `trace` for the
path of states, which can be expanded into moves afterwards.

Letters: 1 = x, -1 = x^-1, 2 = y, -2 = y^-1.

Usage: python3 -I code/acsearch.py "XyyyyxYYYYY" "XXyxyy" [--maxlen 24] [--budget 2000000]
"""
import heapq
import sys

CH = {'x': 1, 'X': -1, 'y': 2, 'Y': -2}
INV_CH = {1: 'x', -1: 'X', 2: 'y', -2: 'Y'}


def parse(s):
    return tuple(CH[c] for c in s)


def show(w):
    return ''.join(INV_CH[a] for a in w)


def red(w):
    out = []
    for a in w:
        if out and out[-1] == -a:
            out.pop()
        else:
            out.append(a)
    return out


def cyc(w):
    w = red(w)
    i, j = 0, len(w)
    while j - i > 1 and w[i] == -w[j - 1]:
        i += 1
        j -= 1
    return tuple(w[i:j])


def inv(w):
    return tuple(-a for a in reversed(w))


def canon_word(w):
    """Least rotation of w or w^-1 (cyclic word up to inversion)."""
    if not w:
        return ()
    best = None
    for v in (w, inv(w)):
        for k in range(len(v)):
            u = v[k:] + v[:k]
            if best is None or u < best:
                best = u
    return best


def apply(m, w):
    out = []
    for a in w:
        out.extend(m[a])
    return cyc(out)


def mk(xi, yi):
    """Automorphism x -> xi, y -> yi (tuples)."""
    return {1: xi, -1: inv(xi), 2: yi, -2: inv(yi)}


X, Y = (1,), (2,)
SIGNED = [mk(a, b) for a, b in [(X, Y), (inv(X), Y), (X, inv(Y)), (inv(X), inv(Y)),
                                (Y, X), (inv(Y), X), (Y, inv(X)), (inv(Y), inv(X))]]
WH = []
for e in (1, -1):
    ye, xe = ((2,) if e == 1 else (-2,)), ((1,) if e == 1 else (-1,))
    WH += [mk(X + ye, Y), mk(ye + X, Y), mk(inv(ye) + X + ye, Y),
           mk(X, Y + xe), mk(X, xe + Y), mk(X, inv(xe) + Y + xe)]


def wh_reduce(ws, ops=None):
    """Greedy Whitehead reduction of a tuple of cyclic words (total length).
    If ops is a list, the indices of the Whitehead automorphisms used are appended to it."""
    ws = [cyc(w) for w in ws]
    L = sum(map(len, ws))
    improved = True
    while improved:
        improved = False
        for k, m in enumerate(WH):
            vs = [apply(m, w) for w in ws]
            M = sum(map(len, vs))
            if M < L:
                ws, L, improved = vs, M, True
                if ops is not None:
                    ops.append(f'W{k}')
                break
    return ws


def is_primitive(w):
    return len(wh_reduce([w])[0]) == 1


def canon_pair(a, b, ops=None):
    """Canonical form of the pair modulo Aut(F2)-reduction; ops (if a list) records the automorphisms."""
    w_ops = []
    a, b = wh_reduce([a, b], w_ops)
    best, best_k = None, None
    for k, m in enumerate(SIGNED):
        p = tuple(sorted((canon_word(apply(m, a)), canon_word(apply(m, b)))))
        if best is None or p < best:
            best, best_k = p, k
    if ops is not None:
        ops.extend(w_ops + [f'S{best_k}'])
    return best


def neighbours(p, with_step=False):
    for i in (0, 1):
        ri, rj = p[i], p[1 - i]
        rots_i = sorted({ri[k:] + ri[:k] for k in range(len(ri))} or {()})
        for s in (rj, inv(rj)):
            rots_j = sorted({s[k:] + s[:k] for k in range(len(s))})
            for a in rots_i:
                for b in rots_j:
                    c = cyc(a + b)
                    yield ((c, rj), (a, b)) if with_step else (c, rj)


def search(r0, r1, maxlen=24, budget=2_000_000, log=None):
    start = canon_pair(cyc(r0), cyc(r1))
    if any(is_primitive(w) for w in start):
        return start, {start: None}, 0
    seen = {start: None}
    pq = [(sum(map(len, start)), start)]
    popped = 0
    while pq and popped < budget:
        _, p = heapq.heappop(pq)
        popped += 1
        if log and popped % 100000 == 0:
            print(f'  popped {popped}, seen {len(seen)}, current length {sum(map(len, p))}', file=log, flush=True)
        for a, b in neighbours(p):
            if len(a) + len(b) > maxlen + 6:
                continue
            q = canon_pair(a, b)
            L = sum(map(len, q))
            if L > maxlen or q in seen:
                continue
            seen[q] = p
            if any(is_primitive(w) for w in q):
                return q, seen, popped
            heapq.heappush(pq, (L, q))
    return None, seen, popped


def explain(path):
    """For consecutive canonical states, recover one step: rotations a, b and the automorphisms used."""
    steps = []
    for p, q in zip(path, path[1:]):
        for (pair, (a, b)) in neighbours(p, with_step=True):
            ops = []
            if canon_pair(*pair, ops=ops) == q:
                steps.append((a, b, ops))
                break
        else:
            raise ValueError('step not reproducible')
    return steps


def trace(seen, q):
    path = []
    while q is not None:
        path.append(q)
        q = seen[q]
    return path[::-1]


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    opts = dict(a.lstrip('-').split('=') for a in sys.argv[1:] if a.startswith('--') and '=' in a)
    r0, r1 = parse(args[0]), parse(args[1])
    hit, seen, popped = search(r0, r1, int(opts.get('maxlen', 24)), int(opts.get('budget', 2_000_000)),
                               log=sys.stderr)
    print('start', ' '.join(show(w) for w in canon_pair(cyc(r0), cyc(r1))))
    print('popped', popped, 'seen', len(seen))
    if hit:
        print('TRIVIAL: reached a primitive relator')
        for q in trace(seen, hit):
            print('  ', ' '.join(show(w) for w in q))
    else:
        print('no primitive relator found within the bounds')
