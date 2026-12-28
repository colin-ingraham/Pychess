"""Piece-square bot (Minimax) against Material (material only) and RandomMoveBot.

    python -m tests.bench_pst speed --depth 3
    python -m tests.bench_pst match --opponent material --depth 2 --pairs 20
    python -m tests.bench_pst match --opponent random --depth 2 --pairs 5

A match plays each random opening twice with colours swapped, so a lopsided
opening helps both bots equally.  Run ``speed`` with nothing else running.
"""

import argparse
import math
import random
import statistics
import time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor, as_completed

from bot import Material, Minimax, RandomMoveBot
from evaluate import evaluate_material, evaluate_pst
from move import EN_PASSANT
from piece import Pawn
from tests.helpers import BLACK, WHITE, standard_game

INF = 10_000_000
OPENING_PLIES = 4
MAX_GAME_PLIES = 240


_pawn_moves = Pawn.possible_moves


def _pawn_moves_without_stale_en_passant(self, board):
    """Workaround: a pawn that double-pushed long ago is still offered for en
    passant.  If a piece now stands on the destination, undo_move wipes it off
    the board, which corrupts the game.  Harmless once the engine is fixed."""
    return [m for m in _pawn_moves(self, board)
            if m.kind != EN_PASSANT or m.destination.piece is None]


Pawn.possible_moves = _pawn_moves_without_stale_en_passant


class Instrumented:
    """Counts nodes, stays quiet, and tolerates the bare score that
    ``Minimax.minimax`` returns for a checkmate on the last ply."""
    nodes = 0

    def minimax(self, *args):
        self.nodes += 1
        result = super().minimax(*args)
        return result if isinstance(result, tuple) else (result, None)

    def choose_move(self, game):
        return self.minimax(self.color, self.color, game, 0, -INF, INF)[1]


class PstBot(Instrumented, Minimax):
    pass


class MaterialBot(Instrumented, Material):
    pass


def make_move(game, move):
    game.apply_move(move)
    game.current_player = (game.player2 if game.current_player is game.player1
                           else game.player1)
    game.state_freq[game.make_state()] += 1


def random_position(seed, plies):
    """A live position reached by ``plies`` random moves."""
    rng = random.Random(seed)
    while True:
        game = standard_game()
        game.state_freq[game.make_state()] += 1
        for _ in range(plies):
            moves = game.generate_legal_moves(game.current_player.color)
            if not moves:
                break
            make_move(game, rng.choice(moves))
        color = game.current_player.color
        if not game.is_game_over(game.generate_legal_moves(color), color)[0]:
            return game


def play_game(opponent, depth, seed, pst_color):
    random.seed(seed)
    game = random_position(seed, OPENING_PLIES)
    other = BLACK if pst_color == WHITE else WHITE
    rival = (MaterialBot("Material", other, depth) if opponent == "material"
             else RandomMoveBot("Random", other))
    bots = {pst_color: PstBot("PST", pst_color, depth), other: rival}
    seconds = Counter()
    turns = Counter()
    reason, winner = None, None
    while len(game.moves) < MAX_GAME_PLIES:
        color = game.current_player.color
        reason, winner = game.is_game_over(game.generate_legal_moves(color), color)
        if reason:
            break
        start = time.perf_counter()
        move = bots[color].choose_move(game)
        seconds[color] += time.perf_counter() - start
        turns[color] += 1
        make_move(game, move)
    result = "draw" if winner is None else ("win" if winner.color == pst_color else "loss")
    return {
        "result": result, "reason": reason or "Move limit", "plies": len(game.moves),
        "color": pst_color, "seed": seed,
        "material": evaluate_material(game, pst_color),
        "pst_ms": 1000 * seconds[pst_color] / max(turns[pst_color], 1),
        "rival_ms": 1000 * seconds[other] / max(turns[other], 1),
    }


def match(opponent, depth, pairs, workers, first_seed):
    start = time.perf_counter()
    jobs = [(opponent, depth, seed, color)
            for seed in range(first_seed, first_seed + pairs) for color in (WHITE, BLACK)]
    with ProcessPoolExecutor(workers) as pool:
        futures = [pool.submit(play_game, *job) for job in jobs]
        games = [f.result() for f in as_completed(futures)]
    tally = Counter(g["result"] for g in games)
    points = {"win": 1, "draw": 0.5, "loss": 0}
    by_pair = {}
    for g in games:
        by_pair.setdefault(g["seed"], []).append(points[g["result"]])
    pair_scores = [statistics.mean(p) for p in by_pair.values()]
    score = statistics.mean(pair_scores)
    error = (1.96 * statistics.stdev(pair_scores) / math.sqrt(len(pair_scores))
             if len(pair_scores) > 1 else float("nan"))
    print(f"\n== PST vs {opponent}, depth {depth}: {len(games)} games ==")
    print(f"W {tally['win']}  D {tally['draw']}  L {tally['loss']}   "
          f"score {score:.1%} +/- {error:.1%} (95%, by opening pair)")
    if 0 < score < 1:
        print(f"Elo difference about {-400 * math.log10(1 / score - 1):+.0f}")
    print("endings:", dict(Counter(f"{g['result']}: {g['reason']}" for g in games)))
    for color in (WHITE, BLACK):
        print(f"as {color}:", dict(Counter(g["result"] for g in games if g["color"] == color)))
    draws = [g["material"] for g in games if g["result"] == "draw"]
    if draws:
        print("material lead of PST in drawn games:", sorted(draws))
    print(f"plies: median {statistics.median(g['plies'] for g in games):.0f}, "
          f"max {max(g['plies'] for g in games)}")
    print(f"ms per move under parallel load: PST {statistics.mean(g['pst_ms'] for g in games):.0f}, "
          f"rival {statistics.mean(g['rival_ms'] for g in games):.0f}")
    print(f"wall time {time.perf_counter() - start:.0f}s", flush=True)


def speed(depths):
    positions = [random_position(seed, plies)
                 for seed, plies in enumerate((0, 6, 12, 20, 30, 40, 60, 80))]
    print("== Cost of one evaluation call ==")
    for evaluate in (evaluate_material, evaluate_pst):
        loops = 1000
        start = time.perf_counter()
        for _ in range(loops):
            for game in positions:
                evaluate(game, WHITE)
        cost = (time.perf_counter() - start) / (loops * len(positions))
        print(f"{evaluate.__name__:<18} {cost * 1e6:6.1f} us")
    print(f"\n== Search, {len(positions)} fixed positions, one process ==")
    print(f"{'bot':<12} {'depth':>5} {'avg s':>7} {'max s':>7} {'nodes':>8} {'nodes/s':>8}")
    for depth in depths:
        times = {PstBot: [], MaterialBot: []}
        nodes = Counter()
        for i, game in enumerate(positions):
            color = game.current_player.color
            for cls in (PstBot, MaterialBot) if i % 2 else (MaterialBot, PstBot):
                random.seed(i)  # same root shuffle for both bots
                bot = cls("Bench", color, depth)
                start = time.perf_counter()
                bot.choose_move(game)
                times[cls].append(time.perf_counter() - start)
                nodes[cls] += bot.nodes
        for cls, secs in times.items():
            print(f"{cls.__name__:<12} {depth:>5} {statistics.mean(secs):>7.3f} {max(secs):>7.3f} "
                  f"{nodes[cls]:>8} {nodes[cls] / sum(secs):>8.0f}", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("mode", choices=("speed", "match"))
    parser.add_argument("--opponent", choices=("material", "random"), default="material")
    parser.add_argument("--depth", type=int, default=2)
    parser.add_argument("--pairs", type=int, default=10)
    parser.add_argument("--workers", type=int, default=8)
    parser.add_argument("--seed", type=int, default=1000)
    args = parser.parse_args()
    if args.mode == "speed":
        speed(range(1, args.depth + 1))
    else:
        match(args.opponent, args.depth, args.pairs, args.workers, args.seed)


if __name__ == "__main__":
    main()
