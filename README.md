# Ollama PDF RAG Assistant

A simple local RAG application using:
- Gradio for the user interface
- pdfplumber for PDF text extraction
- CharacterTextSplitter for chunking
- Ollama `nomic-embed-text` for embeddings
- FAISS for vector search
- Ollama `llama3.1` for answer generation

## 1. Prerequisites

1. Install Ollama: https://ollama.com/
2. Make sure your Ollama model names match the names configured in `app.py`.

Open a terminal and download the models:

```bash
ollama pull nomic-embed-text
ollama pull llama3.1
```

Check installed model tags:

```bash
ollama list
```

If your Llama model has a different tag, change `LLM_MODEL` near the top of `app.py` to the exact tag shown by `ollama list`.

> Note: `llama3.1` commonly refers to the 8B model in Ollama. Use the exact model tag you already have installed.

## 2. Create a virtual environment (recommended)

Windows:

```powershell
python -m venv venv
.\venv\Scripts\activate
```

## 3. Install Python dependencies

```bash
python -m pip install -r requirements.txt
```

## 4. Start Ollama

Ollama usually runs in the background on Windows after installation. If needed, open a separate terminal and run:

```bash
ollama serve
```

Do not start a second Ollama server if one is already running.

## 5. Run the app

From this folder:

```bash
python app.py
```

Open the local Gradio URL printed in the terminal, usually:

http://127.0.0.1:7860

## 6. Use the app

1. Upload a text-based PDF.
2. Click **Process PDF**.
3. Wait for the chunk count confirmation.
4. Enter a question about the PDF.
5. Click **Ask AI**.

## Notes

- The starter app processes up to the first five PDF pages, matching the original example. To process every page, change `pdf.pages[:5]` to `pdf.pages`.
- Scanned PDFs may need OCR; pdfplumber extracts embedded text but does not perform OCR.
- FAISS data is held in memory and is rebuilt when you process a PDF or restart the app.
- This is a teaching/demo starter project, not a production document service.
