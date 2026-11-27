# Run: python3 -I code/cpp/test_macro.py  (after building code/cpp/acs2)
# Independent check of the macro normal forms (shares no code with acs2.cpp).
import random, subprocess, sys, importlib
from fractions import Fraction
sys.path.insert(0, '/home/user/sair-acc/code')
inv02 = importlib.import_module('02_ms_classes').invariant
INV = {'x':'X','X':'x','y':'Y','Y':'y'}
def red(w):
    o=[]
    for c in w:
        if o and o[-1]==INV[c]: o.pop()
        else: o.append(c)
    return ''.join(o)
def cyc(w):
    w=red(w)
    while len(w)>1 and w[0]==INV[w[-1]]: w=w[1:-1]
    return w
def inv(w): return ''.join(INV[c] for c in reversed(w))
def twisted(w, d):
    """Syllables (factor, value) of the twisted-cyclically reduced kernel part, and eps."""
    h=0; f=[]
    for c in w:
        if c in 'yY': h += 1 if c=='y' else -1; continue
        q, r = divmod(h, d); v = Fraction(2)**q * (1 if c=='x' else -1)
        if f and f[-1][0]==r: v += f.pop()[1]
        if v: f.append((r, v))
    eps=h
    while len(f)>1 and (f[0][0]+eps)%d==f[-1][0]:
        r,v=f.pop(0); q,r2=divmod(r+eps,d); v=v*Fraction(2)**q; r3,v3=f.pop(); t=v+v3
        if t: f.append((r3,t))
    return f, eps
def v2(fr):
    n,dd=fr.numerator,fr.denominator; k=0
    while n%2==0: n//=2; k+=1
    while dd%2==0: dd//=2; k-=1
    return k
def key(f, eps, d):
    # canonical form up to conjugacy: twisted rotation (first syllable to the end, shifted by eps)
    # and conjugation by powers of y (shift all factors; a shift by d doubles every value)
    best=None
    for s in range(d):
        g=[((r+s)%d, v*Fraction(2)**((r+s)//d)) for r,v in f]
        for _ in range(max(1,len(g))):
            if g:
                m=min(v2(v) for _,v in g); t=tuple((r, v/Fraction(2)**m) for r,v in g)
            else: t=()
            best = t if best is None or t<best else best
            if g:
                r,v=g.pop(0); q,r2=divmod(r+eps,d); g.append((r2, v*Fraction(2)**q))
    return (eps, best)
random.seed(7)
lines=[]; meta=[]
while len(lines)<3000:
    d=random.randint(2,5); w=cyc(''.join(random.choice('xXyY') for _ in range(random.randint(3,22))))
    if w.count('y')-w.count('Y') not in (1,-1): continue
    lines.append('P %d %s'%(d,w)); meta.append(('P',d,w))
while len(lines)<6000:
    n=random.randint(2,8); w=cyc(''.join(random.choice('xXyY') for _ in range(random.randint(3,22))))
    if w.count('x')-w.count('X')!=-1: continue
    lines.append('B %d %s'%(n,w)); meta.append(('B',n,w))
import tempfile; SP=tempfile.mkdtemp()
open(SP+'/tm.in','w').write('\n'.join(lines)+'\n')
out=subprocess.run(['/home/user/sair-acc/code/cpp/acs2','--test',SP+'/tm.in'],capture_output=True,text=True,env={'MACRO_TEST':'1'}).stdout.split()
bad=0; used={'P':0,'B':0}; shorter={'P':0,'B':0}
for (k,par,w),o in zip(meta,out):
    if o=='-': continue
    used[k]+=1; shorter[k]+= len(o)<len(w)
    if k=='P':
        f1,e1=twisted(w,par); f2,e2=twisted(o,par)
        ok = key(f1,e1,par)==key(f2,e2,par)
    else:
        o2 = o if o.count('x')-o.count('X')==-1 else inv(o)
        ok = inv02(par, 'x'+w)[0]==inv02(par,'x'+o2)[0]
    if not ok:
        bad+=1
        if bad<6: print('MISMATCH',k,par,w,o)
print('checked',used,'shorter',shorter,'mismatches',bad)
