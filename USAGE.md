# NQUEENS(1)

## NAME

nqueens — find nonattacking queens and sort their boards into symmetry families.

## SYNOPSIS

```text
python3 nqueens.py [--n N | --range FIRST LAST] [--compare] [--show-families]
```

Run these commands from this folder. Needs Python 3.10 or newer. Nothing to install.

## DESCRIPTION

Put exactly n queens on an n × n board. No shared rows, columns, or diagonals.
The program finds every solution, then groups rotated and reflected copies.
The queens do not negotiate. An attack means the placement gets rejected.

## OPTIONS

- `--n N`: board size. Default: 8. Must be at least 1.
- `--range FIRST LAST`: solve every size from FIRST through LAST, including both.
  Use this instead of `--n`.
- `--compare`: also check every permutation and confirm both solvers found the
  exact same boards. This checks n! candidates, so keep n small.
- `--show-families`: print one board from each family, its tuple, and its stabilizer.
- `--help`: show the command help.

## EXAMPLES

```bash
python3 nqueens.py --n 4 --show-families
python3 nqueens.py --n 8 --compare
python3 nqueens.py --range 4 10
```

Four queens gives 2 solutions in 1 family. Eight queens gives 92 solutions in
12 families: eleven families of size 8 and one of size 4.

## NOTES

All solutions are found before symmetry grouping. The search does not use
symmetry pruning. It keeps every solution in memory, so larger n costs more time
and space. `--compare` gets slow especially quickly.

Sizes 2 and 3 correctly return zero solutions. Size 1 returns one; all eight
named operations fix it. Checking symmetry closure alone does not prove the
solver found everything: an entire missing family could slip past that check.

## CHECKS

```bash
python3 -m unittest -v
```

Tests cover known counts, solver agreement, symmetry rules, and invalid input.
See `README.md` for the longer math explanation and count references.
