import chromadb                                   # [chromadb] The vector database
from ingest import DB_DIR                         # [ours] Borrow the setting from ingest.py. Watch: none of ingest's prints appear (the chef lesson!)
import os                                         # [Python standard library] Reads environment variables
from openai import OpenAI                         # [openai, pip] OpenAI's official library

MODEL = "gpt-4o-mini"                   # [ours] The model you picked in Step A
client = OpenAI(api_key=os.environ["OpenAI_Learn"])   # [openai] Your connection to OpenAI, using your stored key. Never print this

RULES = """You are the help assistant for Tatra Cycles.
Use ONLY the facts in the context cards below. Never invent facts that are not in the cards.
If a card states a general rule that covers the question, apply it to the specific case.
Example: a card says the staff discount starts after a 3-month probation, and someone in their first week asks if they get it. Answer: no, not until probation is complete.
Only if no card covers the topic at all, reply exactly: "I don't know based on the Tatra Cycles documents."
After your answer, list the sources you used as [file, page]."""

def search(question, n=5):
    """Find the n cards whose meaning sits closest to the question."""
    db = chromadb.PersistentClient(path=DB_DIR)   # [chromadb] Open the saved shelf. No re-reading the PDFs
    collection = db.get_collection("tatra")       # [chromadb] Fetch the existing shelf by name
    results = collection.query(query_texts=[question], n_results=n)   # [chromadb] Turns the question into 384 numbers too, then finds the n closest cards

    hits = []                                         # [ours] Empty list, loop, append: your pattern again
    for text, meta, dist in zip(results["documents"][0], results["metadatas"][0], results["distances"][0]):   # [Python] zip = walk 3 lists side by side, one item from each per round
        hits.append({"text": text, "file": meta["file"], "page": meta["page"], "distance": dist})
    return hits

def answer(question):
    """Search for the closest cards, then have the AI answer from them only."""
    hits = search(question)                                              # Phase 4: fetch 3 cards
    context = "\n\n".join(f"[{h['file']}, page {h['page']}]\n{h['text']}" for h in hits)   # Glue the 3 cards into one text block, each with its address on top (a list comprehension inside join)
    response = client.responses.create(                                  # [openai] One API call = one request to the AI
        model=MODEL,
        instructions=RULES,                                              # [openai] The rules it must follow
        input=f"Context cards:\n{context}\n\nQuestion: {question}",      # [openai] The cards plus the question
    )
    return response.output_text                                          # [openai] Just the AI's reply text

if __name__ == "__main__":
    question = input("Ask a question: ")
    print("\n" + answer(question))                                       # + = glue two pieces of text together