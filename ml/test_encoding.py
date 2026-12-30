import ml.encoding
from game import Game
from player import Player

p1 = Player("P1", "White")
p2 = Player("P2", "Black")
e = ml.encoding.encode(Game(p1, p2))
print(f"Shape: {e.shape}")


