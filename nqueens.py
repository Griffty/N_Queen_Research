"""Solve n-queens and explain its symmetry families using the eight elements of D4.

A board is a tuple: board[row] is the column of that row's queen (zero-based).
The main solver uses backtracking. A permutation solver provides a simple,
independent comparison. Both enumerate every solution before symmetry grouping;
there is no symmetry pruning that could accidentally discard a family member.

Run: python3 nqueens.py --n 8 --compare --show-families
"""

import argparse
from collections import Counter
from dataclasses import dataclass
from itertools import permutations
from time import perf_counter


Board = tuple[int, ...]


@dataclass
class SearchResult:
    solutions: list[Board]
    seconds: float
    counters: dict[str, int]


@dataclass(frozen=True)
class Family:
    representative: Board
    members: frozenset[Board]
    stabilizer: tuple[str, ...]


def require_positive_n(n: int) -> None:
    if n < 1:
        raise ValueError("n must be at least 1")


def is_solution(board: Board) -> bool:
    """Check rows, columns, bounds, and diagonals independently of either solver."""
    n = len(board)
    if n < 1 or sorted(board) != list(range(n)):
        return False
    # Queens share a diagonal exactly when row-column or row+column agrees.
    return (
        len({row - col for row, col in enumerate(board)}) == n
        and len({row + col for row, col in enumerate(board)}) == n
    )


def solve_permutations(n: int) -> SearchResult:
    """Check n! permutations, each already using every row and column once."""
    require_positive_n(n)
    started = perf_counter()
    solutions = []
    candidates = 0
    for board in permutations(range(n)):
        candidates += 1
        if is_solution(board):
            solutions.append(board)
    return SearchResult(
        solutions, perf_counter() - started,
        {"complete permutations checked": candidates},
    )


def solve_backtracking(n: int) -> SearchResult:
    """Place queens row by row and stop exploring a branch at its first conflict.

    Invariant: board contains a nonattacking placement in rows 0..len(board)-1.
    The three sets record exactly its occupied columns and diagonals.
    Every column is considered for the next row. A rejected placement already
    attacks a queen, so no extension can repair it. Thus pruning loses no valid
    solution. Each full placement has one unique row-by-row construction, so
    the algorithm produces every solution exactly once.
    """
    require_positive_n(n)
    started = perf_counter()
    solutions = []
    board: list[int] = []
    used_columns: set[int] = set()
    used_differences: set[int] = set()
    used_sums: set[int] = set()
    counters = {
        "states visited (including empty and complete boards)": 0,
        "placements tried": 0,
        "placements rejected immediately": 0,
    }

    def search(row: int) -> None:
        counters["states visited (including empty and complete boards)"] += 1
        if row == n:
            # Freeze this solution before backtracking changes the working list.
            solutions.append(tuple(board))
            return

        for col in range(n):
            counters["placements tried"] += 1
            difference, total = row - col, row + col
            if (
                col in used_columns
                or difference in used_differences
                or total in used_sums
            ):
                counters["placements rejected immediately"] += 1
                continue

            # Try this queen, then search the next row.
            board.append(col)
            used_columns.add(col)
            used_differences.add(difference)
            used_sums.add(total)
            search(row + 1)
            # Undo this choice so the next column starts from the same state.
            used_sums.remove(total)
            used_differences.remove(difference)
            used_columns.remove(col)
            board.pop()

    search(0)
    return SearchResult(solutions, perf_counter() - started, counters)


def rotate(board: Board) -> Board:
    """Rotate 90 degrees clockwise: (row, col) -> (col, n-1-row)."""
    n = len(board)
    rotated = [0] * n
    for row, col in enumerate(board):
        # The old column becomes the new row.
        rotated[col] = n - 1 - row
    return tuple(rotated)


def reflect(board: Board) -> Board:
    """Reflect left to right: (row, col) -> (row, n-1-col)."""
    n = len(board)
    return tuple(n - 1 - col for col in board)


def symmetries(board: Board) -> dict[str, Board]:
    """Return all eight GROUP ELEMENTS, even when some give the same board.

    r is clockwise rotation; s is left-right reflection. In r^k s, reflection
    happens first. Keeping duplicate images here is essential for counting the
    stabilizer: different group elements may fix the same arrangement.
    """
    images = {}
    current = board
    for name in ("e", "r", "r^2", "r^3"):
        images[name] = current
        current = rotate(current)
    current = reflect(board)
    for name in ("s", "rs", "r^2s", "r^3s"):
        images[name] = current
        current = rotate(current)
    return images


def classify(solutions: list[Board]) -> list[Family]:
    """Partition a complete solution set into D4-orbits.

    Each orbit has one canonical key: its lexicographically smallest board.
    This is simply a reproducible representative, not an extra chess rule.
    Check closure and orbit-stabilizer as explicit computational safeguards;
    those checks support the experiment, while the proof explains all n.
    """
    solution_set = set(solutions)
    if len(solution_set) != len(solutions):
        raise ValueError("The solution list contains duplicate boards")
    if solution_set and len({len(board) for board in solution_set}) != 1:
        raise ValueError("All boards must have the same size")

    families: dict[Board, Family] = {}
    for board in solutions:
        if not is_solution(board):
            raise ValueError("Cannot classify an invalid solution")
        # An orbit counts distinct boards, so repeated images collapse here.
        members = frozenset(symmetries(board).values())
        # Every board in this family gets the same smallest-tuple key.
        representative = min(members)
        if representative in families:
            continue
        # All symmetry images must be present in the supplied solution set.
        if not members <= solution_set:
            raise ValueError("The solution set is not closed under board symmetries")
        # Count fixing operations, including ones that give identical images.
        stabilizer = tuple(
            name for name, image in symmetries(representative).items()
            if image == representative
        )
        if len(members) * len(stabilizer) != 8:
            raise ValueError("Orbit-stabilizer check failed")
        families[representative] = Family(representative, members, stabilizer)

    ordered = [families[key] for key in sorted(families)]
    if sum(len(family.members) for family in ordered) != len(solutions):
        raise ValueError("Symmetry families do not partition the solutions")
    return ordered


def draw_board(board: Board) -> str:
    return "\n".join(
        " ".join("Q" if col == queen_col else "." for col in range(len(board)))
        for queen_col in board
    )


def positive_int(value: str) -> int:
    try:
        n = int(value)
    except ValueError as error:
        raise argparse.ArgumentTypeError("must be a positive integer") from error
    if n < 1:
        raise argparse.ArgumentTypeError("must be a positive integer")
    return n


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    size = parser.add_mutually_exclusive_group()
    size.add_argument("--n", type=positive_int, default=8, help="board size (default: 8)")
    size.add_argument(
        "--range", type=positive_int, nargs=2, metavar=("FIRST", "LAST"),
        dest="size_range", help="an inclusive range of board sizes",
    )
    parser.add_argument(
        "--compare", action="store_true",
        help="also enumerate n! permutations and verify the exact same solution set",
    )
    parser.add_argument(
        "--show-families", action="store_true",
        help="draw one representative of each symmetry family",
    )
    args = parser.parse_args()
    if args.size_range and args.size_range[0] > args.size_range[1]:
        parser.error("FIRST must not exceed LAST")
    sizes = range(args.size_range[0], args.size_range[1] + 1) if args.size_range else [args.n]

    for n in sizes:
        result = solve_backtracking(n)
        families = classify(result.solutions)
        distribution = Counter(len(family.members) for family in families)
        print(f"\nn = {n}: {len(result.solutions)} solutions; {len(families)} symmetry families")
        if families:
            terms = " + ".join(f"{count} x {size}" for size, count in sorted(distribution.items()))
            print(f"Families x family size: {terms} = {len(result.solutions)}")
            print("Orbit-stabilizer verified for every family: orbit size x stabilizer size = 8")
        print(f"Backtracking search: {result.seconds:.6f} seconds")
        for label, count in result.counters.items():
            print(f"  {label}: {count:,}")

        if args.compare:
            reference = solve_permutations(n)
            # Compare the actual boards, not just the number of solutions.
            if set(reference.solutions) != set(result.solutions):
                raise RuntimeError("The two solvers disagree")
            print(f"Permutation search: {reference.seconds:.6f} seconds; exact solution sets agree")
            for label, count in reference.counters.items():
                print(f"  {label}: {count:,}")
            print("Search timings exclude symmetry classification; counters measure different work.")

        if args.show_families:
            for index, family in enumerate(families, 1):
                print(f"\nFamily {index}: orbit size {len(family.members)}, "
                      f"stabilizer size {len(family.stabilizer)}")
                print(f"Stabilizer: {', '.join(family.stabilizer)}")
                print(f"Queen columns by row (zero-based): {family.representative}")
                print(draw_board(family.representative))


if __name__ == "__main__":
    main()
