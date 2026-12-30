"""``Game.setup_from_fen``: loading positions through the constructor, and rejecting bad FENs."""

import unittest

from game import Game
from player import Player
from tests.helpers import (
    BLACK,
    WHITE,
    ChessTestCase,
    legal_moves_from,
    play,
    square_tile,
    standard_game,
    submit,
)

START = "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq -"


def load(fen, white_first=True):
    players = [Player("W", WHITE), Player("B", BLACK)]
    return Game(*(players if white_first else reversed(players)), show_board=False, fen=fen)


class LoadFenTest(ChessTestCase):
    def test_start_position_matches_setup_pieces(self):
        self.assertEqual(load(START).make_state(), standard_game().make_state())

    def test_move_counter_fields_are_optional(self):
        self.assertEqual(load(START + " 0 1").make_state(), load(START).make_state())

    def test_side_to_move_with_either_player_order(self):
        for white_first in (True, False):
            for letter, color in (("w", WHITE), ("b", BLACK)):
                with self.subTest(white_first=white_first, letter=letter):
                    game = load(START.replace(" w ", f" {letter} "), white_first)
                    self.assertEqual(game.current_player.color, color)

    def test_position_with_en_passant_matches_the_same_position_played_out(self):
        cases = {
            "rnbqkbnr/1pp1pppp/p7/3pP3/8/8/PPPP1PPP/RNBQKBNR w KQkq d6": ("e4", "a6", "e5", "d5"),
            "rnbqkbnr/pppp1ppp/8/8/P2Pp3/8/1PP1PPPP/RNBQKBNR b KQkq d3": ("a3", "e5", "a4", "e4", "d4"),
        }
        for fen, moves in cases.items():
            with self.subTest(fen=fen):
                loaded, played = load(fen), play(standard_game(), *moves)
                self.assertEqual(loaded.make_state(), played.make_state())
                self.assertIsNotNone(loaded.en_passant_square())

    def test_en_passant_from_a_fen_can_be_played_and_undone(self):
        game = load("4k3/8/8/3pP3/8/8/8/4K3 w - d6")
        self.assertIs(game.en_passant_rights, square_tile(game, "d6"))
        before = game.make_state()
        self.assertTrue(submit(game, "exd6"))
        self.assertEmpty(game, "d5")
        self.assertOccupied(game, "d6", "Pawn", WHITE)
        game.undo_move(game.moves[-1])
        self.assertEqual(game.make_state(), before)

    def test_no_en_passant_without_the_field(self):
        game = load("4k3/8/8/3pP3/8/8/8/4K3 w - -")
        self.assertEqual(legal_moves_from(game, "e5"), {"e6"})

    def test_only_pawns_on_their_home_rank_double_push(self):
        game = load("4k3/p6p/8/2p5/5P2/8/P6P/4K3 w - -")
        expected = {"a2": {"a3", "a4"}, "f4": {"f5"}, "a7": {"a6", "a5"}, "c5": {"c4"}}
        for square, destinations in expected.items():
            with self.subTest(square=square):
                self.assertEqual(legal_moves_from(game, square), destinations)


class InvalidFenTest(unittest.TestCase):
    INVALID = {
        "empty": "",
        "missing fields": "4k3/8/8/8/8/8/8/4K3 w",
        "seven ranks": "4k3/8/8/8/8/8/4K3 w - -",
        "nine ranks": "4k3/8/8/8/8/8/8/8/4K3 w - -",
        "rank too long": "rnbqkbnrr/8/8/8/8/8/8/4K3 w - -",
        "rank too long by a digit": "4k4/8/8/8/8/8/8/4K3 w - -",
        "rank too short": "4k3/3/8/8/8/8/8/4K3 w - -",
        "unknown letter": "4k3/x7/8/8/8/8/8/4K3 w - -",
        "digit nine": "4k3/9/8/8/8/8/8/4K3 w - -",
        "no white king": "4k3/8/8/8/8/8/8/8 w - -",
        "two black kings": "4k2k/8/8/8/8/8/8/4K3 w - -",
        "pawn on the last rank": "P3k3/8/8/8/8/8/8/4K3 w - -",
        "bad side to move": "4k3/8/8/8/8/8/8/4K3 x - -",
        "bad castling letter": "4k3/8/8/8/8/8/8/4K2R w Kx -",
        "castling right without a rook": "4k3/8/8/8/8/8/8/4K3 w K -",
        "castling right with the king moved": "4k3/8/8/8/8/8/8/3K3R w K -",
        "malformed en passant square": "4k3/8/8/3pP3/8/8/8/4K3 w - d9",
        "en passant without a pushed pawn": "4k3/8/8/4P3/8/8/8/4K3 w - d6",
        "en passant for the wrong side": "4k3/8/8/3pP3/8/8/8/4K3 b - d6",
        "en passant square occupied": "4k3/8/3n4/3pP3/8/8/8/4K3 w - d6",
        "side not to move is in check": "4k3/8/8/8/8/8/8/K3R3 w - -",
    }

    def test_invalid_fens_are_rejected(self):
        for label, fen in self.INVALID.items():
            with self.subTest(label):
                with self.assertRaisesRegex(ValueError, "Invalid FEN"):
                    load(fen)


if __name__ == "__main__":
    unittest.main()
