from pathlib import Path
from pypdf import PdfReader
import chromadb      # [chromadb, installed with pip] The vector database

DOCS_DIR = Path(__file__).resolve().parent.parent / "docs"   # __file__ = this script's own location -> up to src -> up to pdf-chatbot -> docs

def read_pdfs(folder):
    """Return one dict per page: which file, which page, and its text."""   # """ = docstring: a built-in description of what the function does
    pages = []
    for pdf_path in sorted(folder.glob("*.pdf")):
        reader = PdfReader(pdf_path)
        for page_num, page in enumerate(reader.pages, start=1):
            pages.append({
                "file": pdf_path.name,
                "page": page_num,
                "text": page.extract_text() or "",
            })

    return pages


CHUNK_SIZE = 400
OVERLAP = 80

def chunk_pages(pages):
    """Cut each page's text into overlapping chunks, keeping its source and page."""
    chunks = []
    for p in pages:
        text = " ".join(p["text"].split())   
        start = 0
        while start < len(text):
            piece = text[start:start + CHUNK_SIZE]  # Slice: from 'start' up to 400 characters further
            chunks.append({"file": p["file"], "page": p["page"], "text": piece})
            start += CHUNK_SIZE - OVERLAP           # += = "add to itself". Jump forward 320, so the next card re-reads the last 80 characters
    return chunks


DB_DIR = Path(__file__).resolve().parent.parent / "db"  # [ours] Folder where the database is saved (already in .gitignore)

def store_chunks(chunks):
    """Save the chunks in ChromaDB, which turns each one into an embedding automatically."""
    client = chromadb.PersistentClient(path=DB_DIR)               # [chromadb] Persistent = saved to disk in db/, so it survives after the script ends
    collection = client.get_or_create_collection("tatra")          # [chromadb] A collection = one shelf of cards. Made the first time, reused after
    collection.upsert(                                             # [chromadb] upsert = UPdate if the id exists, inSERT if not. Running twice won't duplicate
        ids=[f"chunk-{i}" for i in range(len(chunks))],            # [Python] list comprehension = a one-line loop that builds a list. range(14) = 0 to 13
        documents=[c["text"] for c in chunks],                     # The card texts
        metadatas=[{"file": c["file"], "page": c["page"]} for c in chunks],   # Each card's "address", for citations later
    )
    return collection

if __name__ == "__main__":
    pages = read_pdfs(DOCS_DIR)
    chunks = chunk_pages(pages)
    print(f"{len(pages)} pages -> {len(chunks)} chunks")

    collection = store_chunks(chunks)
    print(f"Stored {collection.count()} chunks in the database")      # [chromadb] .count() = how many cards are on the shelf

    sample = collection.get(ids=["chunk-0"], include=["embeddings"])  # [chromadb] Fetch card 0 along with its coordinates
    vector = sample["embeddings"][0]                                  # [ours: sample, vector]
    print(f"Card 0 became {len(vector)} numbers. First 5: {vector[:5]}")