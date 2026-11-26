"""Rank-2 Whitehead/Nielsen search on cyclic words (strings over xXyY)."""
import collections
INV={'x':'X','X':'x','y':'Y','Y':'y'}
def winv(w): return ''.join(INV[c] for c in reversed(w))
def red(w):
    o=[]
    for c in w:
        if o and o[-1]==INV[c]: o.pop()
        else: o.append(c)
    return ''.join(o)
def cred(w):
    w=red(w)
    while len(w)>1 and w[0]==INV[w[-1]]: w=w[1:-1]
    return w
def ccanon(w):
    w=cred(w); c=[]
    for v in (w,winv(w)):
        for i in range(len(v)): c.append(v[i:]+v[:i])
    return min(c) if c else ''
def subst(m,w): return ''.join(m[c] for c in w)
def mk(img_x,img_y):
    return {'x':img_x,'X':winv(img_x),'y':img_y,'Y':winv(img_y)}
GENS={
 'x->xy':mk('xy','y'),'x->xY':mk('xY','y'),'x->yx':mk('yx','y'),'x->Yx':mk('Yx','y'),
 'y->yx':mk('x','yx'),'y->yX':mk('x','yX'),'y->xy':mk('x','xy'),'y->Xy':mk('x','Xy'),
 'swap':mk('y','x'),'x->X':mk('X','y'),'y->Y':mk('x','Y'),
}
def compose(m1,m2):
    """phi = m1 then m2  (apply m1 first, then m2 to the result letters): phi(c)=m2(m1(c))."""
    return mk(red(subst(m2,m1['x'])),red(subst(m2,m1['y'])))
def orbit_min(w, maxlen_slack=4, budget=200000):
    """Best-first search over Aut(F2) images of cyclic word w; returns {canon: automorphism} for minimal length found."""
    start=ccanon(w); ident=mk('x','y')
    seen={start:ident}; frontier=[start]; best=len(start)
    import heapq
    pq=[(len(start),start)]; n=0
    while pq and n<budget:
        L,u=heapq.heappop(pq); n+=1
        for name,g in GENS.items():
            v=ccanon(red(subst(g,u)))
            if v not in seen and len(v)<=best+maxlen_slack:
                seen[v]=compose(seen[u],g); heapq.heappush(pq,(len(v),v)); best=min(best,len(v))
    m=min(len(k) for k in seen)
    return {k:a for k,a in seen.items() if len(k)==m}
if __name__ == "__main__":
    for name, w in [('braid relator (xyx)^-1 yxy', 'xyxYXY'), ('r1 of R(n,1,1) = x^-2 y x y', 'XXyxy')]:
        mins = orbit_min(w)
        print(f"{name}: Whitehead-minimal forms {sorted(mins)[:6]} (length {len(next(iter(mins)))})")
