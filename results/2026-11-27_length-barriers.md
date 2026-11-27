# Cyclic-length barriers in the solved pool

The [preceding audit](2026-11-27_solved-followup.md) left 4,675 solved presentations in the
`other` category. On those representatives, apply at most two products of signed cyclic forms,
each time requiring that the sum of the two cyclic lengths does not increase. Check for a
primitive relator, a short pair or one of the known quotient reductions after each product.
This adds 285 cases: 284 with two products and one with a single product followed by the
short-pair theorem, which the earlier product pass omitted. The two-product pass
identifies 251 Miller–Schupp $k=1$ endpoints, giving priority to that reduction.
`python3 -I code/inspect_length_barriers.py DATA_DIR` reproduces the counts from the same frozen pool.

## Exact test for a non-increasing product

Let $m,n$ be the cyclically reduced lengths of the two nontrivial relators. Let $\lambda$ be
the largest length, at most $\min(m,n)$, of a common contiguous segment of the two cyclic
words, allowing inversion. A product can keep or decrease the total cyclic length exactly
when $2\lambda\ge\min(m,n)$. Moreover, if $\lambda<\min(m,n)$, the smallest possible change
in the total cyclic length under a product is
$$
\min(m,n)-2\lambda.
$$

To prove this for signed rotations, align a common segment with its inverse at the junction
of the two factors. It cancels, deleting at least $2\lambda$ letters from the product.
Conversely, if neither factor vanishes during reduction at the two junctions, write the
rotations as $A U B$ and $B^{-1} V A^{-1}$, where $B$ cancels freely and $A$ cancels in cyclic
reduction. The canceled segment $BA$ is shared by one word and the inverse of the other
when read cyclically. Thus the total cancellation on each word is at most $\lambda$.
If either factor vanishes, the shared segment already has the length of the shorter word.
So for $\lambda<\min(m,n)$ the least product length is $m+n-2\lambda$. The least total
length retains the shorter word. For $\lambda=\min(m,n)$, align the entire shorter word to
cancel it, which already decreases the sum when replacing the longer word.

The same lower bound holds if the factors can be conjugated arbitrarily before the product.
In the Cayley tree, if the axes of the two conjugates meet, simultaneously conjugate so a
common vertex is at the identity. The factors are then signed rotations of the two cyclic
words. If the axes are disjoint, choose a base vertex at an endpoint of their shortest
bridge. The cyclic product is of the form $u h v h^{-1}$, where $h$ is that bridge and
$u,v$ are translations along the two axes. Its four joins have no cancellation because
the bridge leaves each axis in a third direction. Its cyclic length is $m+n+2|h|$,
so this case gives no better product.

## Allowing changes of basis

Among the 4,390 remaining cases, 77 have no non-increasing product at the original
representative. To check the obstruction after basis changes, first minimise the sum of
the two cyclic lengths by Whitehead moves. For a rank-two pair of cyclic words the four
Nielsen right multiplications suffice for length reduction, with signed permutations and
inner maps accounted for separately. By peak reduction, the equal-length minima are reached
by length-preserving Whitehead moves. Enumerate those moves up to signed permutation of
generators and signed cyclic form and order of the two relators.

| Test at the Whitehead minimum | Cases |
|---|---:|
| The chosen minimum admits a non-increasing product | 4,258 |
| A length-preserving basis change opens such a product | 13 |
| Every minimum in the component is blocked | 119 |

In the last group no path with non-increasing cyclic length can start from a minimum.
This is a statement about the length restriction. The cases in the table were all solved
in the snapshot. If the basis remains at a minimum before the first product, the formula
above gives its least length increase. Among the 119 cases the first-product increases
are 1 for 84 cases, 2 for 15, 3 for 18, and 5 for two.

## An exact length bound on one reconstructed solution

For ac-01359, basis reduction gives `XXYXyxy XXyyxYY`, of total cyclic length 14, with
$X=x^{-1}$ and $Y=y^{-1}$. Both words have length 7 and $\lambda=2$, so the first product
at that pair needs length at least 17. A basis change can first reach length 15.
At cap 16, the full reachable graph in signed cyclic representatives is:

| State | Relator pair | Length | Least length after product | Other states reached by a basis move / by a product |
|---|---|---:|---:|---|
| 1 | `XXYXyxy XXyyxYY` | 14 | 17 | 2, 3 / none |
| 2 | `XXYXYxY XYXyyxYY` | 15 | 16 | 1, 3 / 4, 5 |
| 3 | `XXYXYxyxy XXyXYY` | 15 | 17 | 1, 2 / none |
| 4 | `XXXYXyxxy XYXyyXy` | 16 | 15 | none / 2 |
| 5 | `XXYXYxY XXyXYYxxY` | 16 | 15 | none / 2 |

The table lists the four elementary basis moves and all signed cyclic products, ignoring
self-loops and identifying signed permutations. Whitehead peak reduction joins any two
automorphic states under the cap by elementary basis moves within the cap. For products whose axes are disjoint, the
bridge calculation gives lengths greater than the cap here. No state is a basis, so
cap 16 cannot suffice in this move model from state 1. At cap 17 the explicit path
reaches `X XXXXY` and then the trivial presentation without a further increase. Thus 17
is the least peak from the normalised pair, in the move model permitting common basis
changes. As a second example, ac-00041 is blocked at its length-14 minimum and has a verified
path at cap 15. The same path file contains four further examples of escaping a blocked
minimum. The audit command above replays the six paths and enumerates the cap-16 graph.
[Path file](2026-11-27_length-barrier-paths.txt)

This suggests using the overlap test before increasing the depth of a length-restricted
search. At a blocked minimum, increasing depth alone cannot reach a first product.

## Positive generator weights

Give each generator $x_i$ and its inverse the same weight $w_i>0$. Replace length
with total weight throughout the overlap proof. Each canceled segment removes twice
its weight, and a bridge between disjoint axes adds twice its weight. Writing $m_w,n_w$
for the relator weights and $\lambda_w$ for the largest shared segment weight, a
non-increasing product exists exactly when $2\lambda_w\ge\min(m_w,n_w)$.
If $\lambda_w<\min(m_w,n_w)$, the least change is $\min(m_w,n_w)-2\lambda_w$.
The argument works in any finite rank and for each pair in a tuple of relators.

Write $c(s)$ for the vector of unsigned generator counts in a shared cyclic segment $s$.
The pair admits a non-increasing product exactly when some choice of shared segment
$s$ and multiplier $r_j$ gives $w\cdot(2c(s)-c(r_j))\ge0$. Some strictly positive weighting
satisfies this inequality exactly when the difference vector has a positive coordinate
or is zero.
In the positive-coordinate case that coordinate can be given sufficiently large weight.
Thus a fixed representative is blocked for every choice of positive weights if and only
if, for every shared segment and multiplier, the difference vector is componentwise
nonpositive and nonzero.

Of the 119 solved cases blocked at unweighted Whitehead minima, 76 admit a strictly
decreasing first product under some positive weights at some such minimum. The other
43 are blocked for every positive weighting at every unweighted minimum in the component.
This comparison concerns first products at the unweighted minima. For ac-01359, the relators have
count vectors $(4,3)$ and $(3,4)$ and share the segment `XX`. At weights $(4,1)$ the
relator weights are 19 and 16 and the overlap is 8, so the first product can preserve
weighted length. With weights $(5,1)$ it can decrease it by one. The unweighted first
product at the same pair increases length by at least three.

## Equal-length moves preserve a marked quotient in a fixed basis

For integer generator weights, let $\chi:F\to\mathbb Z/2$ send $x_i$ to $w_i\bmod2$.
Cyclic reduction cancels letters in pairs, so $\chi(r)$ equals the parity of the cyclic
weighted length of $r$. In a product that replaces $r_i$ by $r_i r_j$, allowing arbitrary
conjugation and inversion of either factor, the parity of the change in total length
is $\chi(r_j)$. A product on one level of constant length therefore uses only an even
multiplier, and the parity of every relator is preserved.

In a fixed basis, let $N$ be the normal closure of the even relators. On a constant-length
AC path, $N$ stays fixed and the conjugacy classes up to inversion of the odd relators in
$F/N$ stay fixed. A product changing an even relator by another even one preserves $N$,
and a product changing an odd one by an even one preserves its marked class. Inversion
and conjugation preserve the same data. If relators are reordered, the marks are taken
up to that reordering.

For a balanced trivial presentation in rank two, the two exponent vectors are linearly
independent modulo two. If $\chi\ne0$ and the total weighted length is even, both relators
are odd. Consequently there is no equal-length product. This last conclusion holds even
with common basis changes as long as the path remains on that even length level, since
the exponent vectors remain a basis modulo two. In the unweighted audit, 53 of the 119
blocked cases are on even levels. At odd total length, there is exactly one even relator.
Equal-length products keep it fixed up to conjugation and inversion until a change of
basis or length.

The marked quotient gives a necessary condition for equal-length connectivity. For
example, in the ordinary unweighted metric take $e=x^{11}y$ and
$o_\pm=x^2 y^{\pm1}x^{-1}y^{\mp1}$. Both $o_\pm$ are of length five and map to $x$ in
$F/\langle\!\langle e\rangle\!\rangle\simeq\mathbb Z$, but they are distinct up to signed cyclic
rotation. The only possible equal-length product would replace the odd relator using $e$.
Cross-cancellation deletes at most five of the twelve letters of $e$. If the odd word
disappears completely, the surviving segment of $e$ still has length seven and all its
letters have the same sign, so it has no further cyclic cancellation. Thus there is no
such equal-length product, even allowing arbitrary conjugation of the factors.
