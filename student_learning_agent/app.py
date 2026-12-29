import os
import uuid
import requests
import gradio as gr
import ollama
import chromadb

from pypdf import PdfReader


# =====================================================
# 1. STUDENT MARKS - SIMPLE PYTHON DICTIONARY
# =====================================================

STUDENTS = {
    "rahul": {"RAG": 4, "FastAPI": 8, "Agents": 5},
    "priya": {"RAG": 9, "FastAPI": 8, "Agents": 9},
    "john": {"RAG": 5, "FastAPI": 4, "Agents": 6},
    "david": {"RAG": 8, "FastAPI": 9, "Agents": 7}
}


def get_student_scores(name):
    """Get student marks and identify topics below 6/10."""
    marks = STUDENTS.get(name.lower().strip())

    if not marks:
        return {"error": "Student not found"}

    weak_topics = [
        topic for topic, score in marks.items()
        if score < 6
    ]

    return {
        "student": name,
        "marks": marks,
        "weak_topics": weak_topics
    }


def get_students_below_six():
    """Find students with at least one topic below 6/10."""
    result = []

    for name, marks in STUDENTS.items():
        if any(score < 6 for score in marks.values()):
            result.append(name.title())

    return result


# =====================================================
# 2. CHROMADB - PDF INGESTION AND RAG SEARCH
# =====================================================

chroma = chromadb.PersistentClient(path="./chroma_db")

collection = chroma.get_or_create_collection(
    name="course_materials"
)


def split_text(text, chunk_size=700, overlap=100):
    chunks = []
    start = 0

    while start < len(text):
        chunk = text[start:start + chunk_size].strip()

        if chunk:
            chunks.append(chunk)

        start += chunk_size - overlap

    return chunks


def upload_pdfs(files):
    if not files:
        return "Please upload PDF files."

    total = 0

    for file_path in files:
        reader = PdfReader(file_path)

        for page_number, page in enumerate(reader.pages, start=1):
            text = page.extract_text() or ""

            for chunk in split_text(text):
                embedding = ollama.embeddings(
                    model="nomic-embed-text",
                    prompt=chunk
                )["embedding"]

                collection.add(
                    ids=[str(uuid.uuid4())],
                    documents=[chunk],
                    embeddings=[embedding],
                    metadatas=[{
                        "source": os.path.basename(file_path),
                        "page": page_number
                    }]
                )

                total += 1

    return f"Successfully indexed {total} chunks."


def search_course_material(query):
    """Search uploaded PDF content using ChromaDB."""

    if collection.count() == 0:
        return {"message": "No PDFs uploaded. Please upload course notes first."}

    embedding = ollama.embeddings(
        model="nomic-embed-text",
        prompt=query
    )["embedding"]

    result = collection.query(
        query_embeddings=[embedding],
        n_results=min(3, collection.count())
    )

    output = []

    for doc, meta in zip(
        result["documents"][0],
        result["metadatas"][0]
    ):
        output.append({
            "content": doc,
            "source": meta["source"],
            "page": meta["page"]
        })

    return output


# =====================================================
# 3. FASTAPI DOMAIN API TOOL
# =====================================================

API_URL = "http://127.0.0.1:8000"


def get_revision_modules(topic):
    """Get revision modules from the FastAPI course API."""

    try:
        response = requests.get(
            f"{API_URL}/modules/{topic}",
            timeout=10
        )

        response.raise_for_status()
        return response.json()

    except requests.RequestException as e:
        return {"error": f"Course API unavailable: {e}"}


# =====================================================
# 4. TOOL DEFINITIONS
# =====================================================

tools = [
    {
        "type": "function",
        "function": {
            "name": "get_student_scores",
            "description": "Get a student's marks and identify weak topics below 6 out of 10.",
            "parameters": {
                "type": "object",
                "properties": {
                    "name": {"type": "string"}
                },
                "required": ["name"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "search_course_material",
            "description": "Search uploaded course PDFs for learning content about a topic.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {"type": "string"}
                },
                "required": ["query"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_revision_modules",
            "description": "Get revision modules and practice exercises from the course API.",
            "parameters": {
                "type": "object",
                "properties": {
                    "topic": {"type": "string"}
                },
                "required": ["topic"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_students_below_six",
            "description": "List students who have at least one topic score below 6 out of 10.",
            "parameters": {
                "type": "object",
                "properties": {},
                "required": []
            }
        }
    }
]


# =====================================================
# 5. TOOL EXECUTION
# =====================================================

def execute_tool(name, args):

    if name == "get_student_scores":
        return get_student_scores(args["name"])

    elif name == "search_course_material":
        return search_course_material(args["query"])

    elif name == "get_revision_modules":
        return get_revision_modules(args["topic"])

    elif name == "get_students_below_six":
        return get_students_below_six()

    return "Tool not found"


# =====================================================
# 6. REACT-STYLE AGENT
# =====================================================

def run_agent(question):

    messages = [
        {
            "role": "system",
            "content": """
You are a Student Learning Assistant.

You have three main tools:
1. Student marks tool.
2. RAG PDF search tool.
3. FastAPI revision modules tool.

For a student revision plan:
- First retrieve the student's marks.
- Identify every topic strictly below 6/10.
- Search the uploaded PDFs for each weak topic.
- Get revision modules from the course API for each weak topic.
- Use the actual tool results to create a revision report.
- Do not invent marks or PDF content.
- If a tool fails, clearly mention it.
- Do not treat scores of 6 or above as weak.
- Do not reveal hidden internal reasoning.
"""
        },
        {
            "role": "user",
            "content": question
        }
    ]

    logs = []

    for step in range(10):

        response = ollama.chat(
            model="llama3.2:1b",
            messages=messages,
            tools=tools
        )

        message = response["message"]
        messages.append(message)

        tool_calls = message.get("tool_calls")

        if not tool_calls:
            return message["content"], logs

        for call in tool_calls:

            name = call["function"]["name"]
            args = call["function"]["arguments"]

            logs.append(f"Calling tool: {name}")
            logs.append(f"Arguments: {args}")

            try:
                result = execute_tool(name, args)
            except Exception as e:
                result = {"error": str(e)}

            logs.append(f"Observation: {result}")

            messages.append({
                "role": "tool",
                "content": str(result)
            })

    return "Maximum tool steps reached.", logs


# =====================================================
# 7. GRADIO INTERFACE
# =====================================================

def ask_agent(question):

    if not question.strip():
        return "Please enter a question.", ""

    try:
        answer, logs = run_agent(question)

        return answer, "\n\n".join(logs)

    except Exception as e:
        return f"Error: {e}", "Check Ollama and the model."


with gr.Blocks(title="Student Learning Assistant") as app:

    gr.Markdown("# Student Learning Assistant")
    gr.Markdown("Agentic RAG using Ollama, ChromaDB and FastAPI")

    with gr.Tab("Upload PDFs"):

        files = gr.File(
            file_count="multiple",
            file_types=[".pdf"],
            type="filepath"
        )

        upload_button = gr.Button("Upload and Index")

        upload_result = gr.Textbox(label="Upload Status")

        upload_button.click(
            upload_pdfs,
            inputs=files,
            outputs=upload_result
        )

    with gr.Tab("Ask Agent"):

        question = gr.Textbox(
            label="Enter your question",
            placeholder="Generate a revision plan for Rahul"
        )

        ask_button = gr.Button("Ask Agent")

        answer = gr.Textbox(
            label="Revision Report",
            lines=15
        )

        tool_log = gr.Textbox(
            label="Tool Calls and Observations",
            lines=15
        )

        ask_button.click(
            ask_agent,
            inputs=question,
            outputs=[answer, tool_log]
        )

    gr.Markdown("""
### Try these questions
- Generate a revision plan for Rahul.
- Show John's marks.
- List all students scoring below 6.
- Explain RAG using my uploaded notes.
""")

if __name__ == "__main__":
    app.launch()
