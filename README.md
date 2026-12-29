# 3-Node LangGraph: Router → RAG / SQL → Responder

A small CPU-friendly teaching project using:
- LangGraph for orchestration
- Ollama (`llama3.2:1b`) for responses and SQL generation
- Ollama (`nomic-embed-text`) for embeddings
- ChromaDB for document retrieval
- SQLite for structured employee data

## 1. Requirements

- Python 3.10+
- Ollama installed and running
- Internet access for installing Python packages and downloading Ollama models

## 2. Install

Open a terminal in this project folder:

```bash
python -m venv .venv
```

Windows PowerShell:
```powershell
.venv\Scripts\Activate.ps1
```

macOS/Linux:
```bash
source .venv/bin/activate
```

Install dependencies:
```bash
pip install -r requirements.txt
```

Download models:
```bash
ollama pull llama3.2:1b
ollama pull nomic-embed-text
```

Make sure the Ollama service is running. On Windows, Ollama normally runs in the background. If needed, run `ollama serve` in a separate terminal.

## 3. Prepare data

Run these commands from the project folder:

```bash
python database.py
python documents.py
```

These create `company.db` and `chroma_db/`.

## 4. Start the app

```bash
python main.py
```

Try these questions:
- `What is the company leave policy?` (RAG)
- `How many employees are working in IT?` (SQL)
- `What is the average salary of employees?` (SQL)
- `How many days can employees work from home?` (RAG)

Type `exit` to quit.

## 5. Graph

```mermaid
flowchart TD
    A([START]) --> B[Router]
    B -->|RAG| C[RAG / SQL Retriever]
    B -->|SQL| C
    C --> D[Responder]
    D --> E([END])
```

There are exactly three application nodes. RAG and SQL are branches inside the shared retriever node.

## Notes

- The router uses simple keyword matching for learning purposes; it is not an LLM classifier.
- The SQL connection is opened read-only and query-only. This is a teaching safeguard, not a complete production security design.
- The example expects the `employees` table and Chroma collection to have been initialized before starting `main.py`.
- If you change the documents, rerun `python documents.py` after removing the old `chroma_db` directory if you want a clean rebuild.
