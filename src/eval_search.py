from ask import search                       # [ours] Reuse search() only. No OpenAI call = free
from keyword_search import keyword_search    # [ours] Reuse keyword_search() only. No OpenAI call = free
from hybrid_search import hybrid_search


CASES = [                                    # [ours] (question, keyword in the right card, question type)
    # Original 6
    ("How many holiday days do I get?", "26 days", "original"),
    ("Can I return a used helmet?", "hygiene", "original"),
    ("Can I bring my bike back?", "30 days", "original"),
    ("How long is the e-bike battery warranty?", "500 full charge", "original"),
    ("What does a basic service cost?", "149", "original"),
    ("Do you ship to the USA?", "outside the European", "original"),
    # Exact terms: names, codes, numbers. Keyword search should shine
    ("What is the IT extension number?", "extension 400", "exact"),
    ("Which network is TATRA-STAFF for?", "TATRA-STAFF", "exact"),
    ("What range does the Rysy Trail have?", "110", "exact"),
    ("What is the warranty email address?", "warranty@", "exact"),
    ("How big is the bike hire deposit?", "deposit", "exact"),
    # Everyday wording that doesn't match the document. Meaning search should shine
    ("My laptop is ancient, can I get a new one?", "4 years", "everyday"),
    ("I feel ill and can't come in, what do I do?", "doctor's note", "everyday"),
    ("When do I get my money back?", "7 working days", "everyday"),
    ("Do workers get cheaper stuff?", "25%", "everyday"),
    ("Can I pop in on a Sunday?", "closed on Sundays", "everyday"),
]

def first_hit_rank(search_fn, question, keyword, n):
    """Position of the first card containing the keyword, or None."""
    hits = search_fn(question, n=n)              # search_fn can be ANY search function, passed in like a value
    for rank, h in enumerate(hits, start=1):
        if keyword.lower() in h["text"].lower():
            return rank
    return None

def evaluate(search_fn, label):
    """Run every case through one search method and print scores per question type."""
    for n in (3, 5):
        print(f"\n--- {label}, top {n} ---")
        scores = {}
        for question, keyword, kind in CASES:
            rank = first_hit_rank(search_fn, question, keyword, n)
            s = scores.setdefault(kind, [0, 0, 0])
            s[2] += 1
            if rank:
                s[0] += 1
                s[1] += 1 / rank
            print(f"{'rank ' + str(rank) if rank else 'MISS  '} | {kind:8} | {question}")
        for kind, (found, points, count) in scores.items():
            print(f"  {kind:8} hit rate {found}/{count}   MRR {points / count:.2f}")

evaluate(search, "VECTOR")                       # Note: search, not search(). We hand over the function itself, we don't run it here
evaluate(keyword_search, "BM25")
evaluate(hybrid_search, "HYBRID")