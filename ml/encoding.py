import torch

def encode(game):
    # 12 Boards, each with 8x8 tiles
    board = torch.zeros(12, 8, 8)
    grid_offset = {"Pawn": 0, "Knight": 1, "Bishop": 2, "Rook": 3, "Queen": 4, "King": 5}

    for piece in game.pieces:
        grid = grid_offset[piece.name]
        if piece.color == "Black":
            grid += 6
        row = 8 - piece.tile.rank
        col = ord(piece.tile.file) - ord('a')
        board[grid, row, col] = 1
    board = board.flatten()
    player = torch.zeros(1)
    if game.current_player.color == "White":
        player[0] = 1
    return torch.cat([board, player])

def mirror(x):
    # Return the color-flipped twin of an encoded position. Does not modify x.
    board = x[:768].view(12, 8, 8)
    turn = x[768:]

    swapped = torch.cat([board[6:], board[:6]])
    flipped = torch.flip(swapped, dims=[1])
    new_turn = 1 - turn

    return torch.cat([flipped.flatten(), new_turn])