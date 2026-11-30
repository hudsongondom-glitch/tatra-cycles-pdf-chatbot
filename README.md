# Tatra Cycles Help Assistant - PDF Chatbot (RAG)

A chatbot that answers questions **only** from a company's own PDF documents, cites its sources, and says "I don't know" when the answer isn't in them.

Built as a proof of concept for a typical small-business request: *"We want an AI assistant that answers from our FAQs, policies and handbooks, without making things up."*

> All documents in `docs/` belong to **Tatra Cycles, a fictional bike shop** created for this demo. No real company data is used.

## Demo

<!-- Add a screenshot or GIF of the Streamlit chat here -->

| Question | Answer |
|---|---|
| How many holiday days do I get? | 26 days of paid holiday per year. *[Employee Handbook, p1]* |
| Can I return a used helmet? | No, for hygiene and safety reasons. *[Returns and Warranty, p1]* |
| Who is the CEO? | I don't know based on the Tatra Cycles documents. |

## How it works

```
PDFs -> extract text -> cut into overlapping chunks -> embed (meaning vectors) -> ChromaDB
                                                                                    |
Question -> embed -> find the 5 closest chunks -> LLM answers from those chunks only -> answer + sources
```

1. **Ingest** (`src/ingest.py`) - reads each PDF page, cuts the text into 400-character chunks with an 80-character overlap, and stores them in a local ChromaDB vector database with their file and page.
2. **Search** (`src/ask.py`) - turns the question into a vector and retrieves the closest chunks by meaning, not just matching words.
3. **Answer** (`src/ask.py`) - sends the chunks and the question to an OpenAI model with strict rules: use only the documents, apply their rules to specific cases, never invent facts, and cite sources.
4. **Chat UI** (`src/app.py`) - a Streamlit web chat.

## Tech stack

Python - pypdf - ChromaDB (local embeddings, all-MiniLM-L6-v2) - OpenAI API - Streamlit

Embeddings run locally for free, so the document text is only sent to the AI provider for the final answer step.

## Quality checks

`src/test_bot.py` runs an automated test suite after every change:

- factual questions (holidays, warranty, prices, returns, shipping)
- **trap questions** whose answers are not in the documents (CEO, Wi-Fi password), which must return "I don't know"
- **prompt-injection and off-topic attempts**, which must be refused

Issues found and fixed during testing:

| Problem | Root cause | Fix |
|---|---|---|
| Wrong answer to "Can I bring my bike back?" | Search returned warranty chunks, not the returns policy | Retrieve 5 chunks instead of 3 |
| "I don't know" to "Do you ship to the USA?" | Rules too strict to apply "no shipping outside the EU" to the USA | Rule added: apply general rules to specific cases (example chosen to avoid overfitting to the test) |

## Run it yourself

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt

$env:OpenAI_Learn = "sk-..."        # your OpenAI API key (environment variable name used by ask.py)

python src\ingest.py                # build the database (run once, from the project folder)
python src\test_bot.py              # run the test suite
streamlit run src\app.py            # open the chat in your browser
```

## Known limitations and production roadmap

This is a proof of concept. For production I would add:

- **Smarter chunking** - split at headings and sentences instead of fixed character counts, and merge tiny leftover chunks
- **Hybrid search** - keyword search alongside meaning search, plus re-ranking of results
- **OCR** for scanned PDFs that contain no text layer
- **Path handling** so scripts work from any folder
- **Standard key name** (`OPENAI_API_KEY`) and a secrets manager
- **Larger evaluation set**, run several times to catch flaky (non-deterministic) answers
