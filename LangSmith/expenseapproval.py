from typing import TypedDict
from langchain_ollama import ChatOllama

from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import interrupt, Command

import os
import uuid


# =====================================================
# 1. CHECK LANGSMITH CONFIGURATION
# =====================================================
os.environ["LANGSMITH_AGENT_ID"] = "expenseapproval"
os.environ["LANGSMITH_AGENT_ENVIRONMENT"] = "local"
if not os.getenv("LANGSMITH_API_KEY"):
    raise ValueError("LangSmith API key is missing!")

if os.getenv("LANGSMITH_TRACING", "").lower() != "true":
    raise ValueError("LangSmith tracing is not enabled!")

print("LangSmith tracing enabled")
print("Project:", os.getenv("LANGSMITH_PROJECT"))
print("Agent ID:", os.getenv("LANGSMITH_AGENT_ID"))
print("Environment:", os.getenv("LANGSMITH_AGENT_ENVIRONMENT"))


# =====================================================
# 2. INITIALIZE OLLAMA
# =====================================================

llm = ChatOllama(
    model="llama3.2:1b",
    temperature=0
)


# =====================================================
# 3. DEFINE STATE
# =====================================================

class ExpenseState(TypedDict):
    employee: str
    description: str
    amount: int
    ai_analysis: str
    decision: str
    status: str


# =====================================================
# 4. AI ANALYSIS NODE
# =====================================================

def analyze_expense(state: ExpenseState):

    prompt = f"""
    Employee: {state['employee']}
    Description: {state['description']}
    Amount: {state['amount']}

    Analyze this expense and give a short recommendation.
    """

    response = llm.invoke(prompt)

    print("\nAI ANALYSIS:")
    print(response.content)

    return {
        "ai_analysis": response.content
    }


# =====================================================
# 5. HUMAN APPROVAL NODE
# =====================================================

def human_approval(state: ExpenseState):

    decision = interrupt({
        "message": "Human approval required",
        "employee": state["employee"],
        "amount": state["amount"],
        "ai_analysis": state["ai_analysis"]
    })

    return {
        "decision": decision.lower().strip()
    }


# =====================================================
# 6. APPROVAL NODE
# =====================================================

def approve_expense(state: ExpenseState):

    print("\nExpense approved!")

    return {
        "status": "Expense approved successfully"
    }


# =====================================================
# 7. REJECTION NODE
# =====================================================

def reject_expense(state: ExpenseState):

    print("\nExpense rejected!")

    return {
        "status": "Expense rejected"
    }


# =====================================================
# 8. CHECK EXPENSE AMOUNT
# =====================================================

def check_amount(state: ExpenseState):

    if state["amount"] <= 500:
        return "approve"

    return "human"


# =====================================================
# 9. CHECK HUMAN DECISION
# =====================================================

def check_decision(state: ExpenseState):

    if state["decision"] == "approved":
        return "approve"

    return "reject"


# =====================================================
# 10. CREATE GRAPH
# =====================================================

graph = StateGraph(ExpenseState)

graph.add_node("analyze", analyze_expense)
graph.add_node("human_approval", human_approval)
graph.add_node("approve", approve_expense)
graph.add_node("reject", reject_expense)


# =====================================================
# 11. CONNECT NODES
# =====================================================

graph.add_edge(START, "analyze")

graph.add_conditional_edges(
    "analyze",
    check_amount,
    {
        "approve": "approve",
        "human": "human_approval"
    }
)

graph.add_conditional_edges(
    "human_approval",
    check_decision,
    {
        "approve": "approve",
        "reject": "reject"
    }
)

graph.add_edge("approve", END)
graph.add_edge("reject", END)


# =====================================================
# 12. ADD CHECKPOINTER
# =====================================================

memory = InMemorySaver()

app = graph.compile(
    checkpointer=memory
)


# =====================================================
# 13. USER INPUT
# =====================================================

print("\n===== EXPENSE APPROVAL SYSTEM =====")

employee = input("Enter employee name: ").strip()

description = input("Enter expense description: ").strip()

try:
    amount = int(input("Enter expense amount: "))

    if amount < 0:
        raise ValueError("Expense amount cannot be negative.")

except ValueError as e:
    raise SystemExit(f"Invalid expense amount: {e}")

if not employee or not description:
    raise SystemExit("Employee and description are required.")


# =====================================================
# 14. LANGSMITH RUN CONFIGURATION
# =====================================================

thread_id = str(uuid.uuid4())

config = {
    "configurable": {
        "thread_id": thread_id
    },

    "run_name": "Expense Approval Agent",

    "tags": [
        "LangGraph",
        "Ollama",
        "Human-in-the-Loop",
        "Expense-Approval"
    ],

    "metadata": {
        "agent_id": os.getenv("LANGSMITH_AGENT_ID"),
        "environment": os.getenv("LANGSMITH_AGENT_ENVIRONMENT"),
        "model": "llama3.2:1b",
        "expense_amount": amount,
        "application": "Expense Management"
    }
}


# =====================================================
# 15. EXECUTE GRAPH
# =====================================================

print("\nExecuting Expense Approval Agent...")

result = app.invoke(
    {
        "employee": employee,
        "description": description,
        "amount": amount,
        "ai_analysis": "",
        "decision": "",
        "status": ""
    },
    config=config
)


# =====================================================
# 16. HUMAN-IN-THE-LOOP
# =====================================================

if result.get("__interrupt__"):

    print("\n===== HUMAN APPROVAL REQUIRED =====")

    approval = input(
        "Enter approved or rejected: "
    ).strip().lower()

    if approval not in ["approved", "rejected"]:
        raise SystemExit("Enter approved or rejected.")

    result = app.invoke(
        Command(resume=approval),
        config=config
    )


# =====================================================
# 17. FINAL RESULT
# =====================================================

print("\n===== FINAL RESULT =====")

print("Employee:", employee)

print("Expense Amount:", amount)

print("Status:", result["status"])

print("\nThread ID:", thread_id)

print("\nCheck LangSmith dashboard for execution traces.")