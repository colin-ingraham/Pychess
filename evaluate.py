# PIECE TABLES
PAWN_TABLE = [
    [0, 0, 0, 0, 0, 0, 0, 0],
    [50, 50, 50, 50, 50, 50, 50, 50],
    [10, 10, 20, 30, 30, 20, 10, 10],
    [5, 5, 10, 25, 25, 10, 5, 5],
    [0, 0, 0, 20, 20, 0, 0, 0],
    [5, -5, -10, 0, 0, -10, -5, 5],
    [5, 10, 10, -20, -20, 10, 10, 5],
    [0, 0, 0, 0, 0, 0, 0, 0]
]

KNIGHT_TABLE = [
    [-50,-40,-30,-30,-30,-30,-40,-50],
    [-40,-20,  0,  0,  0,  0,-20,-40],
    [-30,  0, 10, 15, 15, 10,  0,-30],
    [-30,  5, 15, 20, 20, 15,  5,-30],
    [-30,  0, 15, 20, 20, 15,  0,-30],
    [-30,  5, 10, 15, 15, 10,  5,-30],
    [-40,-20,  0,  5,  5,  0,-20,-40],
    [-50,-40,-30,-30,-30,-30,-40,-50],
]

BISHOP_TABLE = [
    [-20,-10,-10,-10,-10,-10,-10,-20],
    [-10,  0,  0,  0,  0,  0,  0,-10],
    [-10,  0,  5, 10, 10,  5,  0,-10],
    [-10,  5,  5, 10, 10,  5,  5,-10],
    [-10,  0, 10, 10, 10, 10,  0,-10],
    [-10, 10, 10, 10, 10, 10, 10,-10],
    [-10,  5,  0,  0,  0,  0,  5,-10],
    [-20,-10,-10,-10,-10,-10,-10,-20],
]

ROOK_TABLE = [
    [0,  0,  0,  0,  0,  0,  0,  0],
    [5, 10, 10, 10, 10, 10, 10,  5],
    [-5,  0,  0,  0,  0,  0,  0, -5],
    [-5,  0,  0,  0,  0,  0,  0, -5],
    [-5,  0,  0,  0,  0,  0,  0, -5],
    [-5,  0,  0,  0,  0,  0,  0, -5],
    [-5,  0,  0,  0,  0,  0,  0, -5],
    [0,  0,  0,  5,  5,  0,  0,  0],
]

QUEEN_TABLE = [
    [-20,-10,-10, -5, -5,-10,-10,-20],
    [-10,  0,  0,  0,  0,  0,  0,-10],
    [-10,  0,  5,  5,  5,  5,  0,-10],
    [-5,  0,  5,  5,  5,  5,  0, -5],
    [0,  0,  5,  5,  5,  5,  0, -5],
    [-10,  5,  5,  5,  5,  5,  0,-10],
    [-10,  0,  5,  0,  0,  0,  0,-10],
    [-20,-10,-10, -5, -5,-10,-10,-20],
]

KING_MIDDLE_TABLE = [
    [-30,-40,-40,-50,-50,-40,-40,-30],
    [-30,-40,-40,-50,-50,-40,-40,-30],
    [-30,-40,-40,-50,-50,-40,-40,-30],
    [-30,-40,-40,-50,-50,-40,-40,-30],
    [-20,-30,-30,-40,-40,-30,-30,-20],
    [-10,-20,-20,-20,-20,-20,-20,-10],
    [20, 20,  0,  0,  0,  0, 20, 20],
    [20, 30, 10,  0,  0, 10, 30, 20],
]

KING_END_TABLE = [
    [-50,-40,-30,-20,-20,-30,-40,-50],
    [-30,-20,-10,  0,  0,-10,-20,-30],
    [-30,-10, 20, 30, 30, 20,-10,-30],
    [-30,-10, 30, 40, 40, 30,-10,-30],
    [-30,-10, 30, 40, 40, 30,-10,-30],
    [-30,-10, 20, 30, 30, 20,-10,-30],
    [-30,-30,  0,  0,  0,  0,-30,-30],
    [-50,-30,-30,-30,-30,-30,-30,-50],
]
PIECE_TABLES = {"Pawn": PAWN_TABLE, "Knight": KNIGHT_TABLE, "Bishop": BISHOP_TABLE, "Rook": ROOK_TABLE, "Queen": QUEEN_TABLE, "King": [KING_MIDDLE_TABLE, KING_END_TABLE]}
MATERIAL_SCORES = {"Pawn": 100, "Knight": 320, "Bishop": 330, "Rook": 500, "Queen": 900, "King": 20000}

def evaluate_material(game, color):
    white_score = 0
    black_score = 0
    for p in game.pieces:
        if p.color == "White":
            white_score += MATERIAL_SCORES[p.name]
        else:
            black_score += MATERIAL_SCORES[p.name]
    if color == "White":
        return white_score - black_score
    else:
        return black_score - white_score
    

def evaluate_pst(game, color): # Material + Piece Square Tables
    white_score = 0
    black_score = 0
    endgame = is_endgame(game.pieces)
    for p in game.pieces:
        if p.color == "White":
            white_score += MATERIAL_SCORES[p.name] + piece_square_value(p, endgame)
        else:
            black_score += MATERIAL_SCORES[p.name] + piece_square_value(p, endgame)
    if color == "White":
        return white_score - black_score
    else:
        return black_score - white_score


def piece_square_value(piece, endgame):
    # Returns proper piece square table bonus for piece
    if piece.name == "King":
        if endgame:
            table = PIECE_TABLES[piece.name][1]
        else:
            table = PIECE_TABLES[piece.name][0]
    else:
        table = PIECE_TABLES[piece.name]
    if piece.color == "White": # White: Normal Tables
        rank = 8 - piece.tile.rank 
        file = ord(piece.tile.file) - 97
        return table[rank][file]

    else: # Black: Inverted Tables
        rank = piece.tile.rank - 1
        file = ord(piece.tile.file) - 97
        return table[rank][file]


def is_endgame(pieces):
    """Endgame test from the Simplified Evaluation Function.

    True if:
      1. neither side has a queen, or
      2. every side with a queen has no other pieces, or at most one minor piece.
    Pawns and kings never count as "other pieces".
    """
    queens, rooks, minors = {}, {}, {}

    for piece in pieces:
        name = piece.name
        if name == "Queen":
            queens[piece.color] = queens.get(piece.color, 0) + 1
        elif name == "Rook":
            rooks[piece.color] = rooks.get(piece.color, 0) + 1
        elif name == "Knight" or name == "Bishop":
            minors[piece.color] = minors.get(piece.color, 0) + 1

    for color, count in queens.items():
        if count > 1 or rooks.get(color, 0) > 0 or minors.get(color, 0) > 1:
            return False
    return True


