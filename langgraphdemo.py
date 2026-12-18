from typing import TypedDict

from langchain_ollama import ChatOllama
from langchain.tools import tool

from langgraph.graph import (
    StateGraph,
    START,
    END
)

from langgraph.prebuilt import ToolNode


# =====================================================
# 1. OLLAMA
# =====================================================

llm = ChatOllama(
    model="llama3.2:1b",
    temperature=0
)


# =====================================================
# 2. TOOLS
# =====================================================

@tool
def add(a: int, b: int) -> int:
    """Add two numbers."""
    return a + b


@tool
def multiply(a: int, b: int) -> int:
    """Multiply two numbers."""
    return a * b


@tool
def get_student_marks(name: str) -> str:
    """Get student marks."""

    students = {
        "ram": 85,
        "john": 72,
        "alice": 91
    }

    marks = students.get(name.lower())

    if marks is None:
        return "Student not found"

    return f"{name} scored {marks} marks"


tools = [
    add,
    multiply,
    get_student_marks
]


# =====================================================
# 3. BIND TOOLS TO OLLAMA
# =====================================================

llm_with_tools = llm.bind_tools(tools)


# =====================================================
# 4. STATE
# =====================================================

class State(TypedDict):
    messages: list


# =====================================================
# 5. LLM NODE
# =====================================================

def chatbot(state: State):

    response = llm_with_tools.invoke(
        state["messages"]
    )

    return {
        "messages": state["messages"] + [response]
    }


# =====================================================
# 6. TOOL NODE
# =====================================================

tool_node = ToolNode(tools)


# =====================================================
# 7. ROUTING FUNCTION
# =====================================================

def should_continue(state: State):

    last_message = state["messages"][-1]

    if hasattr(last_message, "tool_calls"):

        if last_message.tool_calls:
            return "tools"

    return END


# =====================================================
# 8. CREATE GRAPH
# =====================================================

graph = StateGraph(State)


# Add nodes
graph.add_node("chatbot", chatbot)
graph.add_node("tools", tool_node)


# START → chatbot
graph.add_edge(
    START,
    "chatbot"
)


# chatbot → tools OR END
graph.add_conditional_edges(
    "chatbot",
    should_continue,
    {
        "tools": "tools",
        END: END
    }
)


# tools → chatbot
graph.add_edge(
    "tools",
    "chatbot"
)


# =====================================================
# 9. COMPILE
# =====================================================

app = graph.compile()


# =====================================================
# 10. RUN
# =====================================================

result = app.invoke({
    "messages": [
        (
            "user",
            "What is 25 multiplied by 4?"
        )
    ]
})


# =====================================================
# 11. PRINT
# =====================================================

for message in result["messages"]:
    print(message)