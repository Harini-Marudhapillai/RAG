from fastapi import FastAPI

app = FastAPI(title="Course Revision API")

MODULES = {
    "rag": {
        "topic": "RAG",
        "revision_modules": [
            "RAG architecture",
            "Document chunking",
            "Embeddings",
            "ChromaDB",
            "Retrieval and generation"
        ],
        "practice_exercises": [
            "Explain the RAG pipeline.",
            "Create a ChromaDB collection.",
            "Explain chunk size and overlap."
        ]
    },
    "agents": {
        "topic": "Agents",
        "revision_modules": [
            "Chatbot vs workflow vs agent",
            "Agent foundations",
            "Tool calling",
            "ReAct loop",
            "Planning and memory"
        ],
        "practice_exercises": [
            "Create a calculator tool.",
            "Build an agent with two tools.",
            "Explain the ReAct loop."
        ]
    },
    "fastapi": {
        "topic": "FastAPI",
        "revision_modules": [
            "FastAPI application",
            "GET and POST endpoints",
            "Path and query parameters",
            "Pydantic models",
            "HTTP status codes"
        ],
        "practice_exercises": [
            "Create a GET endpoint.",
            "Create a POST endpoint.",
            "Test APIs using Postman."
        ]
    }
}


@app.get("/")
def home():
    return {"message": "Course Revision API is running"}


@app.get("/modules/{topic}")
def get_modules(topic: str):
    return MODULES.get(
        topic.lower(),
        {
            "topic": topic,
            "revision_modules": [],
            "practice_exercises": [],
            "message": "Topic not found"
        }
    )
