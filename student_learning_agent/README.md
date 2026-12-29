# Simple Student Learning Assistant – Agentic RAG

This version does NOT use SQLite. Student marks are stored in a Python dictionary inside `app.py`.

## Requirements
- Python 3.10+
- Ollama installed and running

## 1. Install packages

```bash
pip install -r requirements.txt
```

## 2. Download models

```bash
ollama pull llama3.2:3b
ollama pull nomic-embed-text
```

## 3. Start the FastAPI domain API

Terminal 1:

```bash
uvicorn course_api:app --reload --port 8000
```

## 4. Start the Gradio agent

Terminal 2:

```bash
python app.py
```

Open the Gradio URL shown in the terminal, normally:

http://127.0.0.1:7860

## 5. Use the application

1. Upload RAG, FastAPI and Agentic AI PDFs in the Upload PDFs tab.
2. Click Upload and Index.
3. Open Ask Agent.
4. Ask: `Generate a revision plan for Rahul.`
5. Inspect the revision report and tool execution log.

## Sample marks

| Student | RAG | FastAPI | Agents |
|---|---:|---:|---:|
| Rahul | 4 | 8 | 5 |
| Priya | 9 | 8 | 9 |
| John | 5 | 4 | 6 |
| David | 8 | 9 | 7 |

A topic is weak only when its score is strictly below 6/10.

## Project files
- `app.py`: dictionary, PDF ingestion, ChromaDB, tools, ReAct-style loop and Gradio.
- `course_api.py`: FastAPI course modules service.
- `requirements.txt`: dependencies.

## Notes
- Student data is temporary in the sense that it is defined in Python code. Edit the `STUDENTS` dictionary to add or change students.
- ChromaDB persists its vector collection in `./chroma_db`.
- The course API contains sample revision modules. Update them to match your own syllabus.
- The agent uses Ollama tool calling; the model must support tool calls.
- The app is a teaching prototype, not production software. Add input validation, authentication and upload limits before real deployment.
