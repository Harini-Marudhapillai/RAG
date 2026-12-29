import re
import sqlite3
from typing import Literal, TypedDict

from langgraph.graph import END, START, StateGraph
from langchain_chroma import Chroma
from langchain_ollama import ChatOllama, OllamaEmbeddings

DB_PATH = "company.db"
CHROMA_DIRECTORY = "./chroma_db"

llm = ChatOllama(model="llama3.2:1b", temperature=0)
embeddings = OllamaEmbeddings(model="nomic-embed-text")

vectorstore = Chroma(
    persist_directory=CHROMA_DIRECTORY,
    embedding_function=embeddings,
)

class AgentState(TypedDict):
    question: str
    route: str
    context: str
    answer: str

def router_node(state: AgentState):
    """Choose SQL for structured employee-data questions; otherwise choose RAG."""
    question = state["question"].lower()

    sql_keywords = [
        "employee", "employees", "salary", "department",
        "count", "average", "total", "highest", "lowest",
        "database", "how many", "list employees",
    ]

    route = "sql" if any(word in question for word in sql_keywords) else "rag"
    print(f"\nRouter selected: {route.upper()}")
    return {"route": route}

def run_read_only_sql(question: str) -> str:
    """Ask the LLM for one SELECT statement and execute it read-only."""
    schema = """
    employees(
        id INTEGER,
        name TEXT,
        department TEXT,
        salary INTEGER,
        experience INTEGER
    )
    """

    prompt = f"""
Convert the question into one SQLite SELECT query.
Use only this schema: {schema}
Question: {question}
Return only SQL, without Markdown fences.
Do not generate INSERT, UPDATE, DELETE, DROP, PRAGMA, ATTACH, or multiple statements.
"""
    response = llm.invoke(prompt)
    sql_query = response.content.strip()
    sql_query = re.sub(r"^```(?:sql)?\s*|\s*```$", "", sql_query, flags=re.I).strip()

    # Defense in depth: enforce a read-only database connection and one SELECT.
    if not re.match(r"^\s*SELECT\b", sql_query, flags=re.I):
        raise ValueError("The generated query was not a SELECT statement.")
    if ";" in sql_query.rstrip(";"):
        raise ValueError("Only one SQL statement is allowed.")

    uri = f"file:{DB_PATH}?mode=ro"
    conn = sqlite3.connect(uri, uri=True)
    try:
        conn.execute("PRAGMA query_only = ON")
        cursor = conn.cursor()
        cursor.execute(sql_query)
        rows = cursor.fetchall()
        columns = [item[0] for item in cursor.description or []]
        return str([dict(zip(columns, row)) for row in rows])
    finally:
        conn.close()

def retrieval_node(state: AgentState):
    """Second node: execute either the RAG or SQL branch."""
    question = state["question"]

    if state["route"] == "rag":
        results = vectorstore.similarity_search(question, k=2)
        context = "\n\n".join(doc.page_content for doc in results)
        print("RAG documents retrieved.")
    else:
        context = run_read_only_sql(question)
        print("SQL query executed.")
        print("SQL result:", context)

    return {"context": context}

def responder_node(state: AgentState):
    prompt = f"""
You are a helpful company assistant.
Answer the question using only the supplied context.
If the context does not contain the answer, say the information is unavailable.
Do not invent facts.

Context:
{state["context"]}

Question:
{state["question"]}
"""
    response = llm.invoke(prompt)
    return {"answer": response.content}

def route_decision(state: AgentState) -> Literal["rag", "sql"]:
    return state["route"]

def build_graph():
    workflow = StateGraph(AgentState)
    workflow.add_node("router", router_node)
    workflow.add_node("retriever", retrieval_node)
    workflow.add_node("responder", responder_node)

    workflow.add_edge(START, "router")
    workflow.add_conditional_edges(
        "router",
        route_decision,
        {"rag": "retriever", "sql": "retriever"},
    )
    workflow.add_edge("retriever", "responder")
    workflow.add_edge("responder", END)
    return workflow.compile()

app = build_graph()

if __name__ == "__main__":
    print("3-Node LangGraph RAG + SQL application")
    print("Type 'exit' to stop.\n")

    while True:
        question = input("Ask a question: ").strip()
        if question.lower() in {"exit", "quit"}:
            break
        if not question:
            continue

        try:
            result = app.invoke({
                "question": question,
                "route": "",
                "context": "",
                "answer": "",
            })
            print("\nFinal Answer:")
            print(result["answer"])
            print("-" * 60)
        except Exception as exc:
            print(f"\nError: {exc}")
            print("Check that Ollama is running and both models are installed.")
