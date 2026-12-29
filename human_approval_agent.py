from typing import TypedDict
from langchain_ollama import ChatOllama

from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import interrupt, Command


# 1. Initialize Ollama

llm = ChatOllama(
    model="llama3.2:1b",
    temperature=0
)


# 2. Define State

class ExpenseState(TypedDict):
    employee: str
    description: str
    amount: int
    ai_analysis: str
    decision: str
    status: str


# 3. AI Analysis Node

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

    return {"ai_analysis": response.content}


# 4. Human Approval Node

def human_approval(state: ExpenseState):

    decision = interrupt({
        "message": "Human approval required",
        "employee": state["employee"],
        "amount": state["amount"],
        "ai_analysis": state["ai_analysis"]
    })

    return {"decision": decision.lower().strip()}


# 5. Approval Node

def approve_expense(state: ExpenseState):

    print("\nExpense approved!")

    return {"status": "Expense approved successfully"}


# 6. Rejection Node

def reject_expense(state: ExpenseState):

    print("\nExpense rejected!")

    return {"status": "Expense rejected"}


# 7. Check Amount

def check_amount(state: ExpenseState):

    if state["amount"] <= 500:
        return "approve"

    return "human"


# 8. Conditional Routing

def check_decision(state: ExpenseState):

    if state["decision"] == "approved":
        return "approve"

    return "reject"


# 9. Create Graph

graph = StateGraph(ExpenseState)

graph.add_node("analyze", analyze_expense)
graph.add_node("human_approval", human_approval)
graph.add_node("approve", approve_expense)
graph.add_node("reject", reject_expense)


# 10. Connect Nodes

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


# 11. Add Checkpointer

memory = InMemorySaver()

app = graph.compile(checkpointer=memory)


# 12. User Input

employee = input("Enter employee name: ")
description = input("Enter expense description: ")
amount = int(input("Enter expense amount: "))


# 13. Execute Graph

config = {
    "configurable": {
        "thread_id": "expense-101"
    }
}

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


# 14. Human Interaction

if "__interrupt__" in result:

    print("\nHUMAN APPROVAL REQUIRED")

    approval = input(
        "Enter approved or rejected: "
    )

    result = app.invoke(
        Command(resume=approval),
        config=config
    )


# 15. Final Result

print("\nFINAL RESULT")
print(result["status"])