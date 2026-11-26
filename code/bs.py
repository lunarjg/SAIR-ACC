"""Britton reduction in the Baumslag-Solitar group BS(n, n+1) = <x, y | x^-1 y^n x = y^(n+1)>.

Elements are token lists: ('x', +1 / -1) for a stable letter, ('y', a) for y^a.
Pinches:  x^-1 y^(kn) x = y^(k(n+1))   and   x y^(k(n+1)) x^-1 = y^(kn).
"""


def tokens(w):
    """String over xXyY -> token list (adjacent y-powers merged)."""
    out = []
    for c in w:
        if c in 'yY':
            a = 1 if c == 'y' else -1
            if out and out[-1][0] == 'y':
                out[-1] = ('y', out[-1][1] + a)
                if out[-1][1] == 0:
                    out.pop()
            else:
                out.append(('y', a))
        else:
            out.append(('x', 1 if c == 'x' else -1))
    return out


def pinch(n, e1, a, e2):
    """x^e1 y^a x^e2: return the y-exponent it collapses to, or None."""
    if e2 != -e1:
        return None
    if e1 == -1 and a % n == 0:
        return a // n * (n + 1)
    if e1 == 1 and a % (n + 1) == 0:
        return a // (n + 1) * n
    return None


def _push(n, st, tok):
    if tok[0] == 'y':
        if tok[1] == 0:
            return
        if st and st[-1][0] == 'y':
            a = st[-1][1] + tok[1]
            st.pop()
            if a:
                st.append(('y', a))
        else:
            st.append(tok)
        return
    e2 = tok[1]
    if st and st[-1][0] == 'x' and pinch(n, st[-1][1], 0, e2) is not None:
        st.pop()
        return
    if len(st) >= 2 and st[-1][0] == 'y' and st[-2][0] == 'x':
        p = pinch(n, st[-2][1], st[-1][1], e2)
        if p is not None:
            st.pop()
            st.pop()
            _push(n, st, ('y', p))
            return
    st.append(tok)


def reduce(n, toks):
    st = []
    for t in toks:
        _push(n, st, t)
    return st


def cyclic_reduce(n, toks):
    """A cyclically Britton-reduced conjugate, rotated to start with a stable letter (if any)."""
    t = reduce(n, toks)
    while True:
        if not any(k == 'x' for k, _ in t):
            return t
        if t[0][0] == 'y':
            t = reduce(n, t[1:] + [t[0]])
            continue
        if t[-1][0] == 'y':
            ek, a, body = t[-2][1], t[-1][1], t[1:-2]
        else:
            ek, a, body = t[-1][1], 0, t[1:-1]
        p = pinch(n, ek, a, t[0][1])
        if p is None:
            return t
        t = reduce(n, body + [('y', p)])


def xlen(toks):
    return sum(1 for k, _ in toks if k == 'x')


def pattern(toks):
    """(e-pattern, y-exponent vector) of a cyclically reduced token list starting with x."""
    es, av = [], []
    for kind, v in toks:
        if kind == 'x':
            es.append(v)
            av.append(0)
        else:
            av[-1] += v
    return es, av


def show(toks):
    return ' '.join((('x' if v == 1 else 'X') if k == 'x' else 'y^%d' % v) for k, v in toks)
