# Solved presentations beyond the first reductions

Five reconstructed paths cover the last three solved Miller–Schupp orbits of $x$-length
three and both solved orbits of $x$-length five. The IDs identify normalised examples.
[Paths](2026-11-27_solved-followup-paths.txt) · [Frozen class table](data/ms_classes_2026-11-26.csv)

| Representative | Example | Problems in orbit |
|---|---|---:|
| $R(6,2,4)$ | ac-00316 | 15 |
| $R(8,2,6)$ | ac-01909 | 7 |
| $R(9,3,6)$ | ac-00579 | 6 |
| $n=2$, $r_1=x^{-1}(x^{-1}y^{-1}xy)^2$ | ac-04263 | 15 |
| $n=4$, $r_1=x^{-2}y^{-2}xy^{-1}x^{-1}y^{-2}xy$ | ac-03833 | 2 |

All five reach the pair `YYXyX YXXyx`, with $X=x^{-1}$ and $Y=y^{-1}$. The second word gives
$yxy^{-1}=x^2$. Conjugating the first by $y^2$ gives $x^{-1}x_1^{-1}y^{-1}$, which in that
quotient is the primitive word $x^{-3}y^{-1}$, where $x_j=y^jxy^{-j}$. The draft and these paths
together cover all 1,172 recorded solved Miller–Schupp problems, in 54 $\sigma$-orbits.

## What the length-five cases have in common

For the cyclically reduced sign pattern $(-1,-1,+1,\ldots,-1,+1)$ of length $2s+1$, the one-sided
class is specified by the $s$ pairs $(a_{2i}\bmod n,\ a_{2i+1}\bmod(n+1))$, $1\le i\le s$.
Each opposite-sign gap uses the same modulus from the two adjacent lattice generators, so this
surjective residue map kills the exponent lattice. The target has order $(n(n+1))^s$, the index
of that lattice. The double negative sign fixes the rotation. Cyclic reduction requires each
residue to be nonzero. The two length-five examples give the pairs $((1,1),(1,1))$ and $((2,4),(2,1))$.

**Limit of the initial power-conjugacy reduction.** For $n\ge2$, if the second relator is a
free-basis image of $x^{-2}y^dxy^{-d}$ up to conjugacy and inversion, its cyclic Britton pattern in
$\mathrm{BS}(n,n+1)$ has at most one block of each sign. First remove its $y$-exponent sum $b$
with $x\mapsto xy^b$. This preserves $r_0$ up to conjugacy and leaves the exponents in the
opposite-sign gaps unchanged. The base generator then has abelianisation $(\pm1,0)$, so is
conjugate to $x^\gamma$, $\gamma=\pm1$. In rank two, primitive words with the same abelianisation
are conjugate. Extend each to a basis, make the second columns agree by inversion and addition
of multiples of the first column, and use that the kernel of
$\operatorname{Aut}(F_2)\to\mathrm{GL}_2(\mathbb Z)$ is inner.

With the base generator $x^\gamma$, the complementary basis word is $x^c y^\varepsilon$,
$\varepsilon=\pm1$, up to conjugation by a power of $x$, by the same argument with the first
generator held fixed. Take $d>0$ by allowing either sign of $\varepsilon$. The cyclic form is
$$
x^{-2\gamma}y^\varepsilon(x^c y^\varepsilon)^{d-1}
x^\gamma(y^{-\varepsilon}x^{-c})^{d-1}y^{-\varepsilon}.
$$
If $c\ne0$, every opposite-sign gap is $\pm1$, so there are no pinches. The signs of $c,-c$
are opposite, and the occurrences of $x^{-2\gamma}$ and $x^\gamma$ join one block each.
If $c=0$ or $d=1$, the cyclic Britton length is at most three. Inversion preserves the
block assertion. The two length-five orbits, each with two positive blocks, therefore
cannot reach this form while fixing $r_0$.

For the specific representative $r_1=x^{-1}(x^{-1}yxy^{-1})^b$, $b\ge2$, put
$t=x^{-1}yxy^{-1}$ in its quotient. Then $x=t^b$, and elimination gives
$y t^b y^{-1}=t^{b+1}$, with inverse substitution $t\mapsto x^{-1}yxy^{-1}$. In this
Baumslag–Solitar group the first relator maps to $t^{-b}y^{n-1}t^{b+1}y^{-n}$. For $n\ge2$,
its cyclic Britton length is $2n-1$, since neither $b\mid b+1$ nor $b+1\mid b$.
Every primitive word of $y$-exponent sum $-1$ is conjugate in $F(x,y)$ to $x^p y^{-1}$,
whose image has stable length one. Thus this fixed second relator cannot yield a primitive
first relator. The path for $n=b=2$ bypasses the obstruction by changing the fixed relator.

## A shared reduction for $R(3a,a,2a)$

The $\sigma$-partner admits a second relator $x^{-2}y^{2a}xy^{-2a}$. In its quotient
$x_{3a}=x_a^2$, so replace the first relator by $x^{-1}x_a^2 y^{-1}$. In each row, use
the displayed signed cyclic forms, replace the left word by its product with the
right word, then apply the indicated generator inversions to both.

| Left word | Right word | Invert |
|---|---|---|
| $X^2 y^{2a} x Y^{2a}$ | $y^{a+1} X^2 Y^a x$ | $x,y$ |
| $X^2 Y^{a-1} x y^{2a} X Y^a$ | $y^a x Y^a X^2 y$ | $x$ |
| $X Y^a x^2 y^{a+1}$ | $x y x^2 Y^{a-1} X y^a x$ | $x,y$ |

This gives $Z^{-1}PZX,\ Z^{-1}QZx$, with $Z=y^{a-1}$, $U=YX^2$, $P=Y^2 X U$, and $Q=U^2$.
Rotate the right word to $x Z^{-1} Q Z$ and multiply. The new left relator is cyclically
$P Q=Y^2 X U^3$, with $Z^{-1}U^2 Zx$ still the right relator. Hence all $a\ge1$ reduce to the
same fixed one-relator group. The cases $a=1,2,3$ have complete reductions. A uniform
trivialisation for $a\ge4$ remains open here.

## Exact local test in a power-conjugacy quotient

In $H_d=\langle x,y\mid y^dxy^{-d}=x^2\rangle$, $d\ge2$, the kernel of the exponent map to
$\mathbb Z$ is the free product of $d$ copies of $\mathbb Z[1/2]$, indexed by $j\bmod d$ for $x_j$.
Conjugation by $y$, denoted $\theta$, shifts the factors by one. Write a word of
$y$-exponent $\varepsilon=\pm1$ as $gy^\varepsilon$. Whenever the last syllable of $g$ is in the
factor of $\theta^\varepsilon$ of its first syllable, conjugate by the inverse of the
first syllable. This moves that syllable to the end with the shift and combines the two.

The word is conjugate to the image of a primitive word exactly when the process ends with
at most one syllable. If it leaves $\ell\ge2$, the kernel part of the $N$th power has length
$N\ell$, since the twisted boundaries do not cancel. Conjugation changes the length by at
most a constant independent of $N$. The kernel part of $(x^p y^\varepsilon)^N$ has length at
most $N$. If the process ends with one syllable, a power of $y$ moves it into the factor of
$x$ and clears any power-of-two denominator. Zero syllables give $y^\varepsilon$. The rank-two
argument above covers all primitive words of this exponent sum. For $y^{-d}xy^d=x^2$ the same
test applies with the scaling reversed.

## Reusing the theory outside the Miller–Schupp labels

For one cyclic word in rank two, the four maps $x\mapsto xy^{\pm1}$ and $y\mapsto yx^{\pm1}$
suffice for Whitehead length reduction. Left multiplication differs from right multiplication
by an inner automorphism, and the remaining rank-two Whitehead moves are signed permutations
or inner. For the standard $\mathrm{BS}(n,n+1)$ relator, the $x$-moves preserve its cyclic
word and the $y$-moves increase length from $2n+3$ to $4n+2$. For the power-conjugacy
relator with $d\ge2$, the $x$-moves add one letter and the $y$-moves give length
$4d+1>2d+3$. By peak reduction, the minimal cyclic words in each orbit differ only by
signed permutations, rotations and inversion. Thus minimising one relator recognises
its type, and the same basis change carries the other relator into that quotient. When this
is an $H_d$ quotient, the other relator has $y$-exponent $\pm1$ because the pair presents the
trivial group and $H_d$ abelianises to $\mathbb Z$.
For ac-07701 the other word becomes `yXXyyxYXXYx` in $H_2$. It equals
$x_1^{-2}x_3x_2^{-2}x_1y=x^{-4}yx$ there and is conjugate to $x^{-3}y$.

The disjoint counts below use the official manifest at `a0fd6e6` and the frozen November 26
snapshot. The input comprises the 6,268 solved presentations originally labelled `other`.

| Explanation | Additional problems |
|---|---:|
| A primitive relator | 15 |
| Total cyclic length at most 12 after simultaneous basis reduction | 7 |
| An existing Miller–Schupp proof after a basis change | 875 |
| Exact primitive test in a power-conjugacy quotient | 2 |
| The primitive or quotient tests after one non-increasing product | 694 |
| Total | 1,593 |

The 875 comprise 868 cases with $k=1$ and seven in the $R(2,1,1)$ orbit. After those and the
short cases are excluded, 178 presentations have an $H_d$ quotient with $d\ge2$.
The exact test succeeds for two and rules out the primitive step in the recognised quotient
for the other 176. The product pass tried signed cyclic rotations of the two relators.
It found 11 primitive hits, 682 Miller–Schupp hits and one other power-conjugacy hit.
Among the Miller–Schupp hits, ac-08751 reaches the newly verified $n=2$, $k=5$ orbit.
Choose the signed cyclic relators `XXXYXYXXXXYXY` and `yxyxxxyxxyxxyxYXyxxx`.
Replacing the second by their cyclic product gives `XYXyxxyxxyxYX`. Apply successively
$y\mapsto yx^{-1}$, $x\mapsto xy^{-1}$, and the swap of $x,y$. The product is now a signed
cyclic form of the standard $n=2$ relator, and the other relator can be read as
`XyXyxyXyxy`, whose cyclic Britton key is in the orbit of ac-04263.

The remaining 4,675 solved `other` presentations lie outside these tests.

To reproduce the counts, build `pool.json` with `code/01_build_pool.py` using the official
manifest and `results/data/snapshot_ac_2026-11-26T0705Z.json` as `snap_ac.json`. Then run
`python3 -I code/inspect_solved.py DATA_DIR`.
