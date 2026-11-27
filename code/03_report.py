"""Step 3: summary tables used in results/.

  - solved/unsolved classes per x-length k
  - unsolved k=3 classes as canonical R(n, alpha, beta) = <x,y | x^-1 y^n x y^-(n+1), x^-2 y^alpha x y^beta>
  - k=3 classes grouped by the Whitehead-minimal form of x^-2 y^alpha x y^beta (Aut(F2)-type of r1)

Usage: python3 -I code/03_report.py DATA_DIR [--whitehead]
"""
import collections
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def k3_classes(rows):
    cl = collections.defaultdict(lambda: [0, set()])
    for r in rows:
        n, k, es, av = r['ms']['orbit']
        if k != 3:
            continue
        al, be = av[1] % n, av[2] % (n + 1)
        al2, be2 = (n - al) % n, (n + 1 - be) % (n + 1)   # sigma-partner
        c = cl[(n,) + min((al, be), (al2, be2))]
        c[0] += 1
        c[1].add(r['status'])
    return cl


def main(data, whitehead=False):
    rows = [r for r in json.load(open(os.path.join(data, 'pool.json')))['rows'] if 'ms' in r]
    for field, name in (('cls', 'one-sided classes'), ('orbit', 'sigma-orbits')):
        cl = collections.defaultdict(list)
        for r in rows:
            cl[json.dumps(r['ms'][field])].append(r)
        byk = collections.defaultdict(lambda: [0, 0, 0, 0])
        mixed = 0
        for k, v in cl.items():
            kk = json.loads(k)[1]
            st = {r['status'] for r in v}
            mixed += len(st) > 1
            u = 'solved' not in st
            b = byk[kk]
            b[1 if u else 0] += 1
            b[3 if u else 2] += len(v)
        print(f'{name}: {len(cl)} ({mixed} mixed); k: [solved, unsolved, solved problems, unsolved problems]')
        for k in sorted(byk):
            print(' ', k, byk[k])

    k3 = k3_classes(rows)
    print('\nunsolved k=3 classes (alpha,beta):problems, per n')
    for n in sorted({key[0] for key in k3}):
        items = [f'({a},{b}):{c[0]}' for (nn, a, b), c in sorted(k3.items())
                 if nn == n and 'solved' not in c[1]]
        if items:
            print(f'  n={n}:', ' '.join(items))

    if whitehead:
        import whitehead as W
        fam = collections.defaultdict(list)
        for (n, al, be), (cnt, st) in sorted(k3.items()):
            mins = W.orbit_min('XX' + 'y' * al + 'x' + 'y' * be, maxlen_slack=3, budget=20000)
            fam[min(mins)].append(f"n{n}({al},{be}){'S' if 'solved' in st else 'U'}{cnt}")
        print('\nk=3 classes by Whitehead-minimal form of r1 (S/U = solved/unsolved, then #problems)')
        for key, v in sorted(fam.items(), key=lambda t: (len(t[0]), t[0])):
            print(f'  {key:<16}', ' '.join(v))


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    main(args[0] if args else 'data', whitehead='--whitehead' in sys.argv)
