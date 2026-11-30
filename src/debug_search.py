from ask import search                       # [ours] Borrow only the search part. No AI call, so it's free

for h in search("Do you ship to the USA?"):  # [ours: h] Each hit is one card
    print(f"{h['distance']:.3f} | {h['file']} | {h['text'][:200]}\n")   # [:150] = just the start of each card, so you can scan quickly