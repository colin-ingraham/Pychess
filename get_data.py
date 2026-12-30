import io, requests, zstandard

url = "https://database.lichess.org/lichess_db_eval.jsonl.zst"

with requests.get(url, stream=True) as r, open("sample.jsonl", "w") as out:
    reader = io.TextIOWrapper(zstandard.ZstdDecompressor().stream_reader(r.raw), encoding="utf-8")
    for i, line in enumerate(reader):
        if i >= 300_000:
            break
        out.write(line)

print("done")