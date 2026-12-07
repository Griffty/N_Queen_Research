# The n-queens problem: counting solutions through symmetry

Python 3.10 or newer. Standard library only; nothing to install.

This folder contains the computational project, not presentation slides.

## Run

From this directory:

```bash
python3 nqueens.py --n 8 --compare --show-families
python3 nqueens.py --range 4 10
python3 -m unittest -v
```

`--compare` also runs the permutation solver and checks that both methods return
exactly the same boards. Its n! search becomes expensive as n grows. Start with
n = 4 through 8 for this comparison. Backtracking is the main solver; larger n
still require increasing time and memory because every solution is retained.
`--show-families` draws one representative per family, so use it on small boards.

## Board representation and the two algorithms

A board is a tuple `p`, with `p[row]` giving that row's queen column. Rows and
columns are numbered from zero, with row zero at the top. For example,
`(1, 3, 0, 2)` is one solution for n = 4.

**Permutation enumeration.** A permutation of `range(n)` puts exactly one queen
in each row and column. This connects the candidates to the symmetric group S_n
and reduces the search to n! candidates. Two queens in rows i and j share a
diagonal exactly when `abs(p[i] - p[j]) == abs(i - j)`. The implementation checks
the equivalent condition that all `row-column` values are distinct and all
`row+column` values are distinct. It checks every complete permutation.

**Backtracking.** Place one queen per row, recording occupied columns and both
diagonal identifiers. Reject a choice immediately when it conflicts with a
previous queen. Recurse after a valid choice, then undo that choice to try the
next one. This avoids extending an already impossible partial board.

The recursive invariant is that all placed queens are nonattacking, and the
three sets describe exactly those queens. A conflicting partial board cannot
become valid by adding more queens, so rejecting it is safe. Every solution has
a unique sequence of queen columns by row, and every safe next column is tried.
Consequently, backtracking enumerates all solutions exactly once.

These are both exhaustive search methods. Backtracking avoids large parts of
the search tree rather than constructing and testing every full permutation.
No symmetry reduction is performed inside either search: we count all solutions
first and analyze their symmetry afterward.

## Symmetries and conclusions

For n >= 2, the square's symmetry group D4 has eight elements. Here D4 means the
group of order eight; some texts call it D8. Let r be clockwise rotation by 90
degrees and s be left-right reflection. The elements are
`e, r, r^2, r^3, s, rs, r^2s, r^3s`. In `r^k s`, apply s first.

Rotation sends `(row, col)` to `(col, n-1-row)`; reflection sends it to
`(row, n-1-col)`. These operations preserve row, column, and diagonal attacks,
so they map valid solutions to valid solutions. They satisfy
`r^4 = e`, `s^2 = e`, and `srs = r^-1`.

The **orbit** of Q is the set of distinct boards obtained by these operations.
The **stabilizer** H of Q consists of all group elements that leave Q unchanged.
The program retains all eight group elements when calculating H, even if some
produce duplicate boards. It removes duplicate images only when calculating
the orbit. The representative of a family is its smallest tuple in
lexicographic order. Every member of the same orbit therefore receives the same
representative, while disjoint orbits have different representatives.

The main mathematical result is **orbit-stabilizer**:

    |Orbit(Q)| * |H| = 8.

Here is the reasoning in terms of cosets. The stabilizer H is a subgroup: the
identity fixes Q, compositions of elements fixing Q fix Q, and their inverses
also fix Q. Use composition gh to mean apply h first, then g. Two group elements
g and k give the same board exactly when k^-1 g fixes Q, equivalently when
gH = kH. Thus left cosets of H correspond bijectively to orbit members.
Lagrange's theorem gives |Orbit(Q)| = [D4:H] = 8/|H|.

This result applies to all board sizes n >= 2, regardless of whether solutions
exist. For n = 1 we can still let the abstract group D4 act on the single board:
all eight elements fix it, and the same equation holds. That action is not
faithful; we are not claiming that a one-square board has eight distinguishable
permutations of its squares.

For n = 4, the two solutions form one orbit of size two. Its stabilizer consists
of the four rotations. For n = 8, there are eleven orbits of size eight and one
of size four, giving 11*8 + 1*4 = 92 solutions in 12 families. The size-four
orbit has stabilizer `{e, r^2}`. Orbit-stabilizer explains the family sizes;
it does not alone compute the total number of valid placements for arbitrary n.

The program checks that every generated board is valid, every symmetry image
belongs to the solution set, families partition that set, and every family
satisfies orbit-stabilizer. These finite checks complement the general proof.

## Interpreting efficiency measurements

Search timings exclude symmetry classification. They are single measurements
and vary by machine and run; they are not a rigorous performance benchmark.

- Permutation candidates are **complete** permutations checked for attacks.
- Backtracking states include the empty board, safe partial boards, and solutions.
- Placements tried counts every row/column choice considered, including conflicts.
- Placements rejected counts those immediately blocked by a column or diagonal.

These counters measure different units of work. In particular, do not present
the ratio of permutation candidates to recursive states as a runtime speedup.
The permutation reference also checks bounds and column uniqueness for clarity;
specializing that validation could make it faster without changing the search.

## Independent reference counts

The tests check totals and family counts for n = 1 through 12 against:

- [OEIS A000170: all n-queens solutions](https://oeis.org/A000170).
- [OEIS A002562: solutions up to rotation and reflection](https://oeis.org/A002562).

Both solvers are compared exhaustively for n = 1 through 8. Tests also check the
dihedral relations, preservation of solutions, family membership, stabilizers,
and invalid input.
