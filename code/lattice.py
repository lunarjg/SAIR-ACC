"""The lattice of y-exponent shifts for cyclically reduced elements of BS(n, n+1).

For a cyclic word x^{e_1} y^{a_1} ... x^{e_k} y^{a_k}, moving y^{(n+1)t} rightward through x^-1
(it becomes y^{nt}) or y^{nt} through x (it becomes y^{(n+1)t}) changes (a_1..a_k) by the vector
u_i = -p_i e_{i-1} + q_i e_i, with (p_i, q_i) = (n+1, n) if e_i = -1 and (n, n+1) if e_i = +1
(indices mod k; the move through x^{e_1} is a conjugation).  Two vectors in the same coset of
L = <u_1..u_k> give conjugate elements.  |det L| = (n(n+1))^((k-1)/2) when sum e_i = -1.
"""


def hnf(M):
    """Row Hermite normal form (upper triangular, positive pivots) of a full-rank square matrix."""
    A = [r[:] for r in M]
    k = len(A)
    for c in range(k):
        while True:
            piv = [i for i in range(c, k) if A[i][c] != 0]
            p = min(piv, key=lambda i: abs(A[i][c]))
            A[c], A[p] = A[p], A[c]
            done = True
            for i in range(c + 1, k):
                if A[i][c]:
                    q = A[i][c] // A[c][c]
                    A[i] = [a - q * b for a, b in zip(A[i], A[c])]
                    if A[i][c]:
                        done = False
            if done:
                break
        if A[c][c] < 0:
            A[c] = [-a for a in A[c]]
        for i in range(c):
            q = A[i][c] // A[c][c]
            A[i] = [a - q * b for a, b in zip(A[i], A[c])]
    return A


def lattice(n, es):
    k = len(es)
    M = []
    for i, e in enumerate(es):
        p, q = (n + 1, n) if e == -1 else (n, n + 1)
        row = [0] * k
        row[(i - 1) % k] -= p
        row[i] += q
        M.append(row)
    return M


def reduce_vec(H, v):
    """Unique representative of v modulo the lattice with HNF H."""
    v = list(v)
    for i in range(len(v)):
        q = v[i] // H[i][i]
        v = [a - q * b for a, b in zip(v, H[i])]
    return v


def class_key(n, es, av):
    """Rotation-independent key (pattern, reduced vector) for the one-sided class."""
    k = len(es)
    best = None
    for r in range(k):
        e2 = es[r:] + es[:r]
        a2 = av[r:] + av[:r]
        key = (tuple(e2), tuple(reduce_vec(hnf(lattice(n, e2)), a2)))
        if best is None or key < best:
            best = key
    return best
