"""Tests for evaluate.py: material, piece-square tables and endgame detection."""

import unittest

from bot import Material, Minimax
from evaluate import (
    MATERIAL_SCORES, PIECE_TABLES, evaluate_material, evaluate_pst, is_endgame,
    piece_square_value,
)
from tests.helpers import BLACK, WHITE, piece_at, play, position, standard_game


def mirrored(white, black):
    """The same position with colours swapped and ranks flipped."""
    def flip(tokens):
        return " ".join(t[:-1] + str(9 - int(t[-1])) for t in tokens.split())
    return position(flip(black), flip(white))


def bonus(white, black, square, endgame=False):
    return piece_square_value(piece_at(position(white, black), square), endgame)


class TableTest(unittest.TestCase):
    def test_every_table_is_8x8(self):
        for name, table in PIECE_TABLES.items():
            for grid in (table if name == "King" else [table]):
                with self.subTest(piece=name):
                    self.assertEqual([len(row) for row in grid], [8] * 8)

    def test_all_tables_but_queen_are_left_right_symmetric(self):
        for name, table in PIECE_TABLES.items():
            if name == "Queen":  # deliberately lopsided in the published tables
                continue
            for grid in (table if name == "King" else [table]):
                for row in grid:
                    with self.subTest(piece=name, row=row):
                        self.assertEqual(row, row[::-1])


class SquareLookupTest(unittest.TestCase):
    CASES = [  # white token, same square seen from Black, expected bonus
        ("e4", "e5", 20), ("e2", "e7", -20), ("a7", "a2", 50),
        ("Nf3", "Nf6", 10), ("Na1", "Na8", -50), ("Rd1", "Rd8", 5),
        ("Ra7", "Ra2", 5), ("Qa4", "Qa5", 0), ("Qh4", "Qh5", -5),
    ]

    def test_known_squares_for_both_colours(self):
        for white, black, expected in self.CASES:
            with self.subTest(white=white):
                self.assertEqual(bonus(f"Kg1 {white}", "Kg8", white[-2:]), expected)
            with self.subTest(black=black):
                self.assertEqual(bonus("Kg1", f"Kg8 {black}", black[-2:]), expected)

    def test_king_prefers_the_corner_then_the_centre(self):
        self.assertEqual(bonus("Kg1", "Kg8", "g1", endgame=False), 30)
        self.assertEqual(bonus("Ke4", "Kg8", "e4", endgame=False), -40)
        self.assertEqual(bonus("Kg1", "Kg8", "g1", endgame=True), -30)
        self.assertEqual(bonus("Ke4", "Kg8", "e4", endgame=True), 40)


class EndgameTest(unittest.TestCase):
    CASES = [
        ("Ke1", "Ke8", True),
        ("Ke1 Ra1 Rh1 Bc1", "Ke8 Ra8 Nb8", True),       # no queens
        ("Ke1 Qd1", "Ke8 Qd8", True),
        ("Ke1 Qd1 Nb1 a2 b2", "Ke8 Qd8 Bc8 a7", True),  # queen + one minor
        ("Ke1 Qd1 Nb1 Bc1", "Ke8", False),              # queen + two minors
        ("Ke1 Qd1 Ra1", "Ke8", False),                  # queen + rook
        ("Ke1 Qd1", "Ke8 Qd8 Ra8", False),              # one side fails
        ("Ke1 Qd1", "Ke8 Ra8 Rh8 Nb8", True),           # queenless side is ignored
    ]

    def test_cases(self):
        for white, black, expected in self.CASES:
            with self.subTest(white=white, black=black):
                self.assertIs(is_endgame(position(white, black).pieces), expected)

    def test_opening_is_not_endgame(self):
        self.assertFalse(is_endgame(standard_game().pieces))


class EvaluationTest(unittest.TestCase):
    POSITIONS = [
        ("Kg1 Qd1 Nf3 e4 f2", "Kg8 Ra8 Bc5 d6 h7"),
        ("Ke4 a6 Rb7", "Kc8 Nh5 g3"),
        ("Kc1 Qh5 Rd1 Rh1 Be3 a2", "Ke7 Qa5 Bb4 Nc6 Rf8 e5"),
    ]

    def test_opening_is_level(self):
        for evaluate in (evaluate_material, evaluate_pst):
            for color in (WHITE, BLACK):
                self.assertEqual(evaluate(standard_game(), color), 0)

    def test_score_negates_when_the_point_of_view_flips(self):
        for white, black in self.POSITIONS:
            for evaluate in (evaluate_material, evaluate_pst):
                with self.subTest(white=white, evaluate=evaluate.__name__):
                    game = position(white, black)
                    self.assertEqual(evaluate(game, WHITE), -evaluate(game, BLACK))

    def test_mirrored_position_scores_the_same_for_the_other_colour(self):
        for white, black in self.POSITIONS:
            for evaluate in (evaluate_material, evaluate_pst):
                with self.subTest(white=white, evaluate=evaluate.__name__):
                    self.assertEqual(evaluate(position(white, black), WHITE),
                                     evaluate(mirrored(white, black), BLACK))

    def test_pst_is_material_plus_square_bonuses(self):
        game = position("Kg1 Nf3", "Kg8")  # knight +10, kings cancel
        self.assertEqual(evaluate_material(game, WHITE), MATERIAL_SCORES["Knight"])
        self.assertEqual(evaluate_pst(game, WHITE), MATERIAL_SCORES["Knight"] + 10)

    def test_pst_rewards_central_pawn_but_material_does_not(self):
        game = play(standard_game(), "e4")
        self.assertEqual(evaluate_pst(game, WHITE), 40)
        self.assertEqual(evaluate_material(game, WHITE), 0)

    def test_promotion_counts_as_material(self):
        game = play(position("Kg1 a7", "Kg4"), "a8=Q")
        self.assertEqual(evaluate_material(game, WHITE), MATERIAL_SCORES["Queen"])

    def test_bots_use_the_right_evaluation(self):
        game = play(standard_game(), "e4")
        self.assertEqual(Minimax("P", WHITE).calculate_score(game, WHITE), 40)
        self.assertEqual(Material("M", WHITE).calculate_score(game, WHITE), 0)


if __name__ == "__main__":
    unittest.main()
