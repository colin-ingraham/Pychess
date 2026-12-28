# pyChess

A chess engine written from scratch in pure Python. It has a complete rules engine, a terminal game you can play against a friend or a bot, and minimax bots that can be run against each other.

![Python 3](https://img.shields.io/badge/python-3-3776AB?logo=python&logoColor=white)
![No dependencies](https://img.shields.io/badge/dependencies-none-2ea44f)

<p align="center">
  <img src="docs/gameplay.gif" alt="Replay of the piece-square table bot checkmating the material-only bot in 14 moves" width="640">
</p>

<p align="center"><em>A real game between two of the bots: PST (White) mates Material (Black) in 14 moves.<br>Moves come from the engine and are drawn as a graphic here. The game itself runs in the terminal.</em></p>

## Features

- **Full rules:** legal move generation, check, checkmate, castling, en passant and promotion
- **Every common draw:** stalemate, threefold repetition, the 50-move rule and insufficient material
- **Standard notation:** type moves like `Nf3`, `exd5`, `O-O` or `e8=Q`
- **Bots:** a random mover and two minimax bots with alpha-beta pruning
- **Bot Battleground:** run a series of bot games and get the win/draw/loss record
- **Tested:** more than 450 tests, including move counts checked against published [perft](https://www.chessprogramming.org/Perft_Results) results

## Quick start

You need Python 3. There is nothing to install.

```bash
git clone https://github.com/colin-ingraham/chess.git
cd chess
python chess.py
```

Choose two-player mode, the random bot, or the Material bot. Against a bot, your color is picked at random.

```text
   ────────────────────────
8 | ♖  .  ♗  ♕  ♔  ♗  ♘  ♖  |
7 | .  ♙  ♙  ♙  .  ♙  ♙  ♙  |
6 | ♙  .  ♝  .  .  .  .  .  |   Black:
5 | .  .  .  .  ♙  .  .  .  |
4 | .  .  .  .  ♟  .  .  .  |
3 | .  .  .  .  .  ♞  .  .  |   White:  ♘ (+3)
2 | ♟  ♟  ♟  ♟  .  ♟  ♟  ♟  |
1 | ♜  ♞  ♝  ♛  ♚  .  .  ♜  |
   ────────────────────────
    a  b  c  d  e  f  g  h
```

Captured pieces and the material lead are shown beside the board.

### Entering moves

| Move | Type |
|---|---|
| Pawn move | `e4` |
| Piece move | `Nf3` |
| Capture | `Bxc6`, `exd5` |
| Two pieces can reach the square | `Nbd2`, `R1e2` |
| Castle kingside / queenside | `O-O` / `O-O-O` |
| Promote | `e8=Q` |

## The bots

| Bot | Class | How it picks a move |
|---|---|---|
| Random | `RandomMoveBot` | Plays any legal move |
| Material | `Material` | Minimax search, scoring positions by piece values |
| PST | `Minimax` | The same search, scoring piece values plus piece-square tables |

**Search.** Both minimax bots look a fixed number of half-moves ahead and assume the opponent replies with its best move. Alpha-beta pruning skips lines that can't change the result, and captures are searched first so more lines get skipped. Faster checkmates score higher than slower ones.

**Evaluation.** Material alone can't tell a knight in the center from one stuck in the corner. Piece-square tables fix that by giving each piece a bonus or penalty for the square it stands on. The king has two tables: one keeps it sheltered in the middlegame, the other brings it to the center in the endgame. The values come from the [Simplified Evaluation Function](https://www.chessprogramming.org/Simplified_Evaluation_Function).

## Results

Do piece-square tables make the bot stronger? I played 20 games of PST against Material, with both searching 2 half-moves ahead and swapping colors every game.

| Bot | Wins | Draws | Losses | Score |
|---|:---:|:---:|:---:|:---:|
| **PST** | **14** | 3 | 3 | **77.5%** |
| Material | 3 | 3 | 14 | 22.5% |

A win counts as 1 point and a draw as half. The search is identical for both bots, so the evaluation is the only difference between them. Twenty games is a small sample, so the exact score will vary from run to run.

To run it yourself, start the battleground and enter `2`, `3`, then the number of games:

```bash
python bot_battleground.py
```

## Tests

```bash
python -m unittest
```

The suite uses only the standard library. See [tests/README.md](tests/README.md) for how it is organized and how to add to it.

## Project structure

| File | Purpose |
|---|---|
| `chess.py` | Start here to play |
| `bot_battleground.py` | Runs a series of bot games |
| `game.py` | Game loop, rules, notation, applying and undoing moves |
| `board.py` | Board, tiles and terminal display |
| `piece.py` | How each piece moves |
| `move.py` | Move types and records |
| `bot.py` | The bots and minimax search |
| `evaluate.py` | Piece values, piece-square tables and endgame detection |
| `tests/` | Test suite and benchmarks |

## Roadmap

- FEN import and export
- Chess clocks
