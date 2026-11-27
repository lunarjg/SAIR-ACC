"""Independent checker for paths written by export_acsearch_paths.py (shares no code with acsearch.py).

Usage: python3 -I code/verify_acsearch_paths.py PATHFILE [n,a,b ...]
With triples given, the file must contain exactly one path for each of them and no other path.
Exit status 0 means every path was checked and is valid.
"""
import re
import sys

L = {'x': 1, 'X': -1, 'y': 2, 'Y': -2}


def word(s):
    return [L[c] for c in s]


def reduce(w):
    out = []
    for a in w:
        if out and out[-1] == -a:
            out.pop()
        else:
            out.append(a)
    while len(out) > 1 and out[0] == -out[-1]:
        out = out[1:-1]
    return out


def inverse(w):
    return [-a for a in reversed(w)]


def rotations(w):
    return [w[k:] + w[:k] for k in range(len(w))] or [[]]


def key(w):
    """Cyclic word up to rotation and inversion."""
    w = reduce(w)
    return min(tuple(r) for v in (w, inverse(w)) for r in rotations(v))


def signed_rotation_of(a, w):
    return any(a == r for v in (w, inverse(w)) for r in rotations(v))


def parse_aut(line):
    m = re.match(r'\s*([WS]\d+): x -> ([xXyY]+), y -> ([xXyY]+)', line)
    return m.group(1), {1: word(m.group(2)), 2: word(m.group(3))}


def apply(img, w):
    out = []
    for a in w:
        v = img[abs(a)]
        out.extend(v if a > 0 else inverse(v))
    return reduce(out)


def is_automorphism(img):
    """Nielsen-reduce the pair of images; F2 bases reduce to two letters."""
    u, v = reduce_free(img[1]), reduce_free(img[2])
    for _ in range(1000):
        best = None
        for s in (u, inverse(u)):
            for t in (v, inverse(v)):
                for cand in ((reduce_free(s + t), v), (reduce_free(t + s), v), (u, reduce_free(t + s)), (u, reduce_free(s + t))):
                    if len(cand[0]) + len(cand[1]) < len(u) + len(v) and (best is None or len(cand[0]) + len(cand[1]) < len(best[0]) + len(best[1])):
                        best = cand
        if best is None:
            break
        u, v = best
    return len(u) == 1 and len(v) == 1 and abs(u[0]) != abs(v[0])


def reduce_free(w):
    out = []
    for a in w:
        if out and out[-1] == -a:
            out.pop()
        else:
            out.append(a)
    return out


def fail(msg):
    print('FAILED:', msg)
    sys.exit(1)


def check_block(block, auts):
    lines = block.strip().splitlines()
    m = re.fullmatch(r'R\((\d+),(\d+),(\d+)\)', lines[0].strip())
    if not m or len(lines) < 4:
        fail(f'malformed block header {lines[0]!r}')
    n, a, b = map(int, m.groups())
    if not (n >= 2 and 1 <= a <= n - 1 and 1 <= b <= n):
        fail(f'parameters out of range in {lines[0]!r}')
    rel = lines[1].split()
    if rel != ['Relators:', 'X' + 'y' * n + 'x' + 'Y' * (n + 1), 'XX' + 'y' * a + 'x' + 'y' * b]:
        fail(f'R({n},{a},{b}): relators line does not match R(n,a,b)')
    if not lines[2].startswith('Start:') or lines[2].count('|') != 1:
        fail(f'R({n},{a},{b}): malformed start line')
    for line in lines[3:]:
        if line.count('|') != 2 or not re.fullmatch(r'[xXyY]+ [xXyY]+ \|[ WS0-9]*\| [xXyY]+ [xXyY]+', line.strip()):
            fail(f'R({n},{a},{b}): malformed step line {line!r}')
        if any(op not in auts for op in line.split('|')[1].split()):
            fail(f'R({n},{a},{b}): unknown automorphism in {line!r}')
    return (n, a, b), lines, rel[1:]


def main(path, expected):
    text = open(path).read()
    auts = dict(parse_aut(l) for l in text.splitlines() if re.match(r'\s*[WS]\d+: x ->', l))
    if not auts or not all(is_automorphism(img) for img in auts.values()):
        fail('missing automorphism list, or a listed map is not an automorphism')
    blocks = re.split(r'\n(?=R\()', text)[1:]
    if not blocks:
        fail('no paths found')
    seen = []
    ok_all = True
    for block in blocks:
        (n, a, b), lines, rel = check_block(block, auts)
        seen.append((n, a, b))
        ops, st = lines[2].split(':', 1)[1].split('|')
        pair = [word(rel[0]), word(rel[1])]
        for op in ops.split():
            pair = [apply(auts[op], w) for w in pair]
        state = [word(s) for s in st.split()]
        ok = sorted(map(key, pair)) == sorted(map(key, state))
        for line in lines[3:]:
            mv, ops, nxt = line.split('|')
            sa, sb = (word(s) for s in mv.split())
            if signed_rotation_of(sa, state[0]) and signed_rotation_of(sb, state[1]):
                kept = state[1]
            elif signed_rotation_of(sa, state[1]) and signed_rotation_of(sb, state[0]):
                kept = state[0]
            else:
                ok = False
                break
            pair = [reduce(sa + sb), kept]
            for op in ops.split():
                pair = [apply(auts[op], w) for w in pair]
            state = [word(s) for s in nxt.split()]
            ok &= sorted(map(key, pair)) == sorted(map(key, state))
        ok &= min(len(reduce(w)) for w in state) == 1
        print(f'R({n},{a},{b}): {len(lines) - 3} steps, {"OK" if ok else "FAILED"}')
        ok_all &= ok
    if expected is not None and sorted(seen) != sorted(expected):
        fail(f'expected exactly the paths {sorted(expected)}, found {sorted(seen)}')
    if len(set(seen)) != len(seen):
        fail('duplicate path')
    sys.exit(0 if ok_all else 1)


if __name__ == '__main__':
    exp = [tuple(map(int, t.split(','))) for t in sys.argv[2:]] or None
    main(sys.argv[1], exp)
