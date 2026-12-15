import re                                          # [Python standard library] Regular expressions: find text patterns
import chromadb                                    # [chromadb] To read the chunks we already stored
from rank_bm25 import BM25Okapi                    # [rank-bm25, pip] The BM25 scoring formula, ready-made
from ingest import DB_DIR                          # [ours] Same database folder as before
import snowballstemmer                             # [snowballstemmer, pip] Pure-Python stemmers. No compiled files for Smart App Control to block          # [nltk, pip] Classic word-root cutter (Porter, 1980)

STOPWORDS = {                                      # [ours] Filler words that carry no topic. A set {} makes "is it in here?" checks instant
    "i", "me", "my", "we", "our", "you", "your", "it", "its", "they", "them",
    "a", "an", "the", "and", "or", "but", "if", "of", "to", "in", "on", "at", "for", "with", "by", "from",
    "is", "are", "was", "be", "been", "am", "do", "does", "did", "can", "could", "will", "would", "should",
    "what", "when", "where", "which", "who", "how", "why",
    "get", "got", "have", "has", "this", "that", "there", "any", "some", "so", "not", "t",
}

STEMMER = snowballstemmer.stemmer("porter")        # Same Porter algorithm (1980)

def tokenize(text):
    """Lowercase, drop filler words, cut to word roots: 'open on Sundays?' -> ['open', 'sunday']"""
    words = re.findall(r"\w+", text.lower())
    return [STEMMER.stemWord(w) for w in words if w not in STOPWORDS]   # Filter first, then stem what's left

# Build the keyword index ONCE when this file is imported (not on every question)
db = chromadb.PersistentClient(path=DB_DIR)
data = db.get_collection("tatra").get(include=["documents", "metadatas"])    # [chromadb] .get() = fetch ALL cards, no searching
CARDS = [{"text": t, "file": m["file"], "page": m["page"]}
         for t, m in zip(data["documents"], data["metadatas"])]              # Same card shape that search() returns
BM25 = BM25Okapi([tokenize(c["text"]) for c in CARDS])                       # [rank-bm25] Counts which words appear where, and how rare each one is

def keyword_search(question, n=5):
    """Return the n cards with the highest BM25 score for the question."""
    scores = BM25.get_scores(tokenize(question))                             # One score per card, in the same order as CARDS
    best = sorted(range(len(CARDS)), key=lambda i: scores[i], reverse=True)[:n]
    # sorted(...)        = sort the card positions 0, 1, 2...
    # key=lambda i: ...  = "sort each position by its score" (lambda = a tiny one-line function)
    # reverse=True       = highest first;  [:n] = keep the top n
    return [{**CARDS[i], "score": scores[i]} for i in best]                  # ** = copy everything from the card, then add its score

if __name__ == "__main__":
    for h in keyword_search(input("Question: ")):
        print(f"{h['score']:.2f} | {h['file']} p{h['page']} | {h['text'][:80]}")