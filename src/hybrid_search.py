from ask import search                         # Vector search (meaning)
from keyword_search import keyword_search      # BM25 search (exact words)

K = 60                                         # Standard RRF constant (Cormack et al., 2009)

def hybrid_search(question, n=5, pool=10):
    """Get the top 'pool' cards from each method, merge them with RRF, return the top n."""
    vector_hits = search(question, n=pool)
    keyword_hits = keyword_search(question, n=pool)

    points, cards = {}, {}                     # card text -> RRF points, card text -> the card itself
    for hits in (vector_hits, keyword_hits):   # Same loop for both lists
        for rank, h in enumerate(hits, start=1):
            key = h["text"]                    # Same text = same card, whichever method found it
            points[key] = points.get(key, 0) + 1 / (K + rank)    # .get(key, 0) = "its points so far, or 0 if new"
            cards[key] = h

    best = sorted(points, key=points.get, reverse=True)[:n]      # Card texts, highest points first
    return [{**cards[k], "rrf": points[k]} for k in best]

if __name__ == "__main__":
    for h in hybrid_search(input("Question: ")):
        print(f"{h['rrf']:.4f} | {h['file']} p{h['page']} | {h['text'][:80]}")