from game import Game
from bot import *
print("Welcome to Bot Battleground!")

bots = {"1": RandomMoveBot, "2": Minimax, "3": Material}
bot_names = {"1": "RandomMoveBot", "2": "PST", "3": "Material"}

b1 = input("Choose your first bot!\n(1) Random Move Bot\n(2) MiniMax Bot\n(3) Material\nInput :: ")
b2 = input("Choose your second bot!\n(1) Random Move Bot\n(2) MiniMax Bot\n(3) Material\nInput :: ")
games = input("How many games should they play? ")

colors = ["Black", "White"]
b1_color = colors.pop(random.randrange(len(colors)))
b2_color = colors[0]

b1_score = 0
b2_score = 0
draws = 0
for g in range(1, int(games) + 1):
    b1_color, b2_color = b2_color, b1_color

    bot1 = bots[b1](bot_names[b1], b1_color, depth=2)
    bot2 = bots[b2](bot_names[b2], b2_color, depth=2)
    game = Game(bot1, bot2, show_board=False)
    result = game.start_game()
    
    if result == b1_color:
        b1_score += 1
        winner = f"{bot_names[b1]} wins"
    elif result == b2_color:
        b2_score += 1
        winner = f"{bot_names[b2]} wins"
    else:
        draws += 1
        winner = "draw"

    print(f"Game {g} complete, {winner}.")
print("\nSimulation over.")
n1, n2 = bot_names[b1], bot_names[b2]
b1_losses = b2_score
b2_losses = b1_score

print(
    f"{n1} vs {n2} | "
    f"{n1}: {b1_score}W-{draws}D-{b1_losses}L | "
    f"{n2}: {b2_score}W-{draws}D-{b2_losses}L"
)