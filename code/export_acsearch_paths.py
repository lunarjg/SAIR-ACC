"""Write acsearch paths for canonical representatives R(n, alpha, beta) in a checkable text format.

Usage: python3 -I code/export_acsearch_paths.py OUT n,a,b [n,a,b ...]
Check the output with code/verify_acsearch_paths.py.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import acsearch as A  # noqa: E402

HEADER = """AC paths modulo automorphisms for canonical representatives R(n,a,b)
Letters x, y; X and Y denote their inverses. Found by code/acsearch.py; check with
code/verify_acsearch_paths.py.

A state is an unordered pair of cyclic words, each up to rotation and inversion.
Each step line reads "a b | ops | u v": a is a rotation of one current relator or of its
inverse, b is a rotation of the other relator or of its inverse; the first relator is
replaced by the cyclic reduction of ab (an AC-multiplication), the other is kept, and then
the automorphisms ops are applied to both relators in the order listed, giving the state u v.
Automorphisms preserve AC-triviality (Lemma 2.2), so a final relator of length one proves
the start presentation AC-trivial (Lemma 2.3).

Automorphisms (images of x and y):
{auts}
"""


def auts():
    lines = []
    for k, m in enumerate(A.WH):
        lines.append(f'  W{k}: x -> {A.show(m[1])}, y -> {A.show(m[2])}')
    for k, m in enumerate(A.SIGNED):
        lines.append(f'  S{k}: x -> {A.show(m[1])}, y -> {A.show(m[2])}')
    return '\n'.join(lines)


def main(out, specs):
    with open(out, 'w') as f:
        f.write(HEADER.format(auts=auts()))
        for spec in specs:
            n, a, b = map(int, spec.split(','))
            r0 = A.parse('X' + 'y' * n + 'x' + 'Y' * (n + 1))
            r1 = A.parse('XX' + 'y' * a + 'x' + 'y' * b)
            L0 = len(r0) + len(r1)
            hit, seen, popped = A.search(r0, r1, maxlen=L0 + 6, budget=400000)
            if not hit:
                print('no path for', spec)
                continue
            path = A.trace(seen, hit)
            ops0 = []
            assert A.canon_pair(A.cyc(r0), A.cyc(r1), ops=ops0) == path[0]
            f.write(f'\nR({n},{a},{b})\n')
            f.write(f'Relators: {A.show(r0)} {A.show(r1)}\n')
            f.write(f'Start: {" ".join(ops0)} | {A.show(path[0][0])} {A.show(path[0][1])}\n')
            for (sa, sb, ops), q in zip(A.explain(path), path[1:]):
                f.write(f'{A.show(sa)} {A.show(sb)} | {" ".join(ops)} | {A.show(q[0])} {A.show(q[1])}\n')
            print(spec, 'steps', len(path) - 1)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2:])
