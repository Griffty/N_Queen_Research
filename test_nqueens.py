"""Independent counts, solver agreement, and the mathematics of the D4 action."""

from collections import Counter
from math import factorial
import unittest

from nqueens import (
    classify, is_solution, reflect, rotate, solve_backtracking,
    solve_permutations, symmetries,
)


class QueensTests(unittest.TestCase):
    def test_known_solution_and_family_counts(self):
        # OEIS A000170 (total) and A002562 (up to rotations and reflections).
        expected = {
            1: (1, 1), 2: (0, 0), 3: (0, 0), 4: (2, 1), 5: (10, 2),
            6: (4, 1), 7: (40, 6), 8: (92, 12), 9: (352, 46),
            10: (724, 92), 11: (2680, 341), 12: (14200, 1787),
        }
        for n, (total, fundamental) in expected.items():
            with self.subTest(n=n):
                result = solve_backtracking(n)
                self.assertEqual(len(result.solutions), total)
                self.assertEqual(len(set(result.solutions)), total)
                self.assertTrue(all(is_solution(board) for board in result.solutions))
                families = classify(result.solutions)
                self.assertEqual(len(families), fundamental)
                union = set().union(*(family.members for family in families))
                self.assertEqual(union, set(result.solutions))
                self.assertEqual(sum(len(f.members) for f in families), total)
                for family in families:
                    self.assertEqual(len(family.members) * len(family.stabilizer), 8)

    def test_independent_solvers_agree(self):
        for n in range(1, 9):
            with self.subTest(n=n):
                reference = solve_permutations(n)
                self.assertEqual(set(reference.solutions), set(solve_backtracking(n).solutions))
                self.assertEqual(reference.counters["complete permutations checked"], factorial(n))

    def test_dihedral_relations_and_solution_preservation(self):
        for n in range(1, 9):
            for board in solve_backtracking(n).solutions:
                self.assertEqual(rotate(rotate(rotate(rotate(board)))), board)  # r^4 = e
                self.assertEqual(reflect(reflect(board)), board)  # s^2 = e
                self.assertEqual(reflect(rotate(reflect(board))),
                                 rotate(rotate(rotate(board))))  # srs = r^-1
                images = symmetries(board)
                self.assertEqual(len(images), 8)
                self.assertTrue(all(is_solution(image) for image in images.values()))
                expected_orbit = set(images.values())
                for image in expected_orbit:
                    self.assertEqual(set(symmetries(image).values()), expected_orbit)

    def test_four_and_eight_queen_family_structure(self):
        four = classify(solve_backtracking(4).solutions)
        self.assertEqual(len(four[0].members), 2)
        self.assertEqual(four[0].stabilizer, ("e", "r", "r^2", "r^3"))
        eight = classify(solve_backtracking(8).solutions)
        self.assertEqual(Counter(len(f.members) for f in eight), {8: 11, 4: 1})
        special = next(f for f in eight if len(f.members) == 4)
        self.assertEqual(special.stabilizer, ("e", "r^2"))

    def test_one_queen_keeps_eight_group_elements(self):
        family = classify(solve_backtracking(1).solutions)[0]
        self.assertEqual(len(family.members), 1)
        self.assertEqual(len(family.stabilizer), 8)

    def test_search_counter_definitions(self):
        for n in range(1, 9):
            counters = solve_backtracking(n).counters
            # Every accepted placement creates exactly one new recursive state.
            accepted = counters["placements tried"] - counters["placements rejected immediately"]
            self.assertEqual(accepted + 1, counters["states visited (including empty and complete boards)"])

    def test_invalid_input_and_incomplete_orbits(self):
        for solver in (solve_backtracking, solve_permutations):
            for n in (0, -1):
                with self.assertRaises(ValueError):
                    solver(n)
        for board in ((), (0, 0), (0, 2), (0, 1), (0, 1, 2)):
            self.assertFalse(is_solution(board))
        board = (1, 3, 0, 2)
        with self.assertRaises(ValueError):
            classify([board])  # Its reflected counterpart is missing.
        with self.assertRaises(ValueError):
            classify([board, board])
        with self.assertRaises(ValueError):
            classify([(0, 1)])
        with self.assertRaises(ValueError):
            classify([(0,), board])


if __name__ == "__main__":
    unittest.main()
