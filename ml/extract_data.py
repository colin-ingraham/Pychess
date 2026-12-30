# Output Format: fen, score
# Score is centipawns, from White's POV, capped at +-1500. 

import json
import csv
from game import Game
from ml.encoding import encode, mirror
import torch
import time

def extract():
    data = []
    count = 0
    mates = 0
    neg_mate = 0
    with open("ml/data/sample.jsonl", 'r', encoding='utf-8') as f:
        with open("ml/data/pairs.csv", mode="w", newline="", encoding="utf-8") as out:
            writer = csv.writer(out)
            writer.writerow(["fen", "score"])
            for line in f:
                ld = json.loads(line)
                best_eval = max(ld["evals"], key=lambda e: e["depth"])
                if "cp" in best_eval["pvs"][0]:
                    score = min(max(best_eval["pvs"][0]["cp"], -1500), 1500)
                else:
                    score = best_eval["pvs"][0]["mate"]
                    if score < 0:
                        score = -1500
                        neg_mate += 1
                    else:
                        score = 1500
                    mates += 1

                count += 1
                writer.writerow([ld["fen"], score])
    print(f"Task complete. Rows: {count}, Mates: {mates}, Negative Mates: {neg_mate}")

def build_dataset():
    start = time.time()
    with open("ml/data/pairs.csv", 'r', encoding='utf-8') as file:
        e = []
        scores = []
        skipped = 0
        reader = csv.DictReader(file)
        for row in reader:
            fen = row["fen"]
            scores.append(int(row["score"]) / 1500)
            try:
                x = encode(Game(show_board=False, fen=fen, train=True)).to(torch.uint8)
            except ValueError:
                skipped += 1
                continue
            m = mirror(x)
            scores.append(-1 * int(row["score"]) / 1500)
            e.append(x)
            e.append(m)

        X = torch.stack(e)
        y = torch.tensor(scores, dtype=torch.float32)
        t = {"X": X, "y": y}
        torch.save(t, "ml/data/chess_data.pt")
    end = time.time()
    print(f"Time: {end - start}")
    print(f"X Shape: {X.shape}, X type: {X.type()}")
    print(f"y Shape: {y.shape}, y type: {y.type()}, y mean: {y.mean()}")
    print(f"Skipped FENs: {skipped}")
build_dataset()