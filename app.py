
import requests
import gradio as gr
import ollama

from fastapi import FastAPI
from pydantic import BaseModel
from gradio import mount_gradio_app

app = FastAPI(title="Customer Support Assistant")

# =====================================================
# 1. CUSTOMER FAQ API TOOL
# =====================================================

API_URL = "http://127.0.0.1:8001"


def search_faq(query):
    """Search customer FAQ documents using the FastAPI API."""

    try:

        response = requests.post(
            f"{API_URL}/search-faq",
            json={"query": query},
            timeout=30
        )

        response.raise_for_status()

        return response.json()

    except requests.RequestException as e:

        return {"error": f"FAQ API unavailable: {e}"}


# =====================================================
# 2. TOOL DEFINITIONS
# =====================================================

tools = [
    {
        "type": "function",
        "function": {
            "name": "search_faq",
            "description": "Search uploaded FAQ documents for customer questions.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {"type": "string"}
                },
                "required": ["query"]
            }
        }
    }
]


# =====================================================
# 3. TOOL EXECUTION
# =====================================================

def execute_tool(name, args):

    if name == "search_faq":
        return search_faq(args["query"])

    return "Tool not found"


# =====================================================
# 4. REACT-STYLE OLLAMA AGENT
# =====================================================

def run_agent(question):

    messages = [
        {
            "role": "system",
            "content": """
You are a Customer Support Assistant.

You have one main tool:
1. FAQ Search Tool.

Rules:
- Search the FAQ before answering customer questions.
- Use the actual retrieved FAQ information.
- Give simple and clear answers.
- Do not invent company policies.
- Do not provide information that is not in the FAQ.
- If information is unavailable, say:
  Sorry, this information is not available in our FAQ.
- If the search tool fails, clearly mention the error.
- Do not reveal hidden internal reasoning.
"""
        },
        {
            "role": "user",
            "content": question
        }
    ]

    logs = []

    for step in range(5):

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
# 5. CUSTOMER QUERY API
# =====================================================

class CustomerQuery(BaseModel):
    question: str


@app.get("/")
def home():

    return {
        "message": "Customer Support Assistant is running"
    }


@app.post("/customer-query")
def customer_query(data: CustomerQuery):

    answer, logs = run_agent(data.question)

    return {
        "question": data.question,
        "answer": answer,
        "tool_logs": logs
    }


# =====================================================
# 6. GRADIO INTERFACE
# =====================================================

def upload_faq(file):

    if file is None:
        return "Please upload an FAQ PDF."

    try:

        with open(file, "rb") as f:
            contents = f.read()

        response = requests.post(
            f"{API_URL}/upload-faq",
            files={
                "file": (
                    "customer_faq.pdf",
                    contents,
                    "application/pdf"
                )
            },
            timeout=120
        )

        response.raise_for_status()

        return str(response.json())

    except Exception as e:

        return f"Error: {e}"


def ask_customer(question):

    if not question.strip():
        return "Please enter a question.", ""

    try:

        response = requests.post(
            "http://127.0.0.1:8000/customer-query",
            json={"question": question},
            timeout=120
        )

        response.raise_for_status()

        result = response.json()

        return (
            result["answer"],
            "\n\n".join(result["tool_logs"])
        )

    except Exception as e:

        return f"Error: {e}", "Check FastAPI and Ollama."


# =====================================================
# 7. GRADIO APPLICATION
# =====================================================

with gr.Blocks(title="Customer Support Assistant") as demo:

    gr.Markdown("# Customer Support Assistant")

    gr.Markdown(
        "AI FAQ Assistant using Ollama, ChromaDB and FastAPI"
    )

    with gr.Tab("Upload FAQ"):

        file = gr.File(
            label="Upload FAQ PDF",
            file_types=[".pdf"],
            type="filepath"
        )

        upload_button = gr.Button("Upload and Index")

        upload_result = gr.Textbox(
            label="Upload Status"
        )

        upload_button.click(
            upload_faq,
            inputs=file,
            outputs=upload_result
        )

    with gr.Tab("Ask Customer Support"):

        question = gr.Textbox(
            label="Enter your question",
            placeholder="What is the return policy?"
        )

        ask_button = gr.Button("Ask Assistant")

        answer = gr.Textbox(
            label="Customer Support Answer",
            lines=10
        )

        tool_logs = gr.Textbox(
            label="Tool Calls and Observations",
            lines=15
        )

        ask_button.click(
            ask_customer,
            inputs=question,
            outputs=[answer, tool_logs]
        )

    gr.Markdown("""
### Try these questions

- What is the return policy?
- How can I track my order?
- What payment methods are accepted?
- How long does delivery take?
- How can I cancel my order?
- When will I receive my refund?
""")


app = mount_gradio_app(app, demo, path="/gradio")


if __name__ == "__main__":

    import uvicorn

    uvicorn.run(
        app,
        host="127.0.0.1",
        port=8000
    )

import requests
import gradio as gr
import ollama

from fastapi import FastAPI
from pydantic import BaseModel
from gradio import mount_gradio_app

app = FastAPI(title="Customer Support Assistant")

# =====================================================
# 1. CUSTOMER FAQ API TOOL
# =====================================================

API_URL = "http://127.0.0.1:8001"


def search_faq(query):
    """Search customer FAQ documents using the FastAPI API."""

    try:

        response = requests.post(
            f"{API_URL}/search-faq",
            json={"query": query},
            timeout=30
        )

        response.raise_for_status()

        return response.json()

    except requests.RequestException as e:

        return {"error": f"FAQ API unavailable: {e}"}


# =====================================================
# 2. TOOL DEFINITIONS
# =====================================================

tools = [
    {
        "type": "function",
        "function": {
            "name": "search_faq",
            "description": "Search uploaded FAQ documents for customer questions.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {"type": "string"}
                },
                "required": ["query"]
            }
        }
    }
]


# =====================================================
# 3. TOOL EXECUTION
# =====================================================

def execute_tool(name, args):

    if name == "search_faq":
        return search_faq(args["query"])

    return "Tool not found"


# =====================================================
# 4. REACT-STYLE OLLAMA AGENT
# =====================================================

def run_agent(question):

    messages = [
        {
            "role": "system",
            "content": """
You are a Customer Support Assistant.

You have one main tool:
1. FAQ Search Tool.

Rules:
- Search the FAQ before answering customer questions.
- Use the actual retrieved FAQ information.
- Give simple and clear answers.
- Do not invent company policies.
- Do not provide information that is not in the FAQ.
- If information is unavailable, say:
  Sorry, this information is not available in our FAQ.
- If the search tool fails, clearly mention the error.
- Do not reveal hidden internal reasoning.
"""
        },
        {
            "role": "user",
            "content": question
        }
    ]

    logs = []

    for step in range(5):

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
# 5. CUSTOMER QUERY API
# =====================================================

class CustomerQuery(BaseModel):
    question: str


@app.get("/")
def home():

    return {
        "message": "Customer Support Assistant is running"
    }


@app.post("/customer-query")
def customer_query(data: CustomerQuery):

    answer, logs = run_agent(data.question)

    return {
        "question": data.question,
        "answer": answer,
        "tool_logs": logs
    }


# =====================================================
# 6. GRADIO INTERFACE
# =====================================================

def upload_faq(file):

    if file is None:
        return "Please upload an FAQ PDF."

    try:

        with open(file, "rb") as f:
            contents = f.read()

        response = requests.post(
            f"{API_URL}/upload-faq",
            files={
                "file": (
                    "customer_faq.pdf",
                    contents,
                    "application/pdf"
                )
            },
            timeout=120
        )

        response.raise_for_status()

        return str(response.json())

    except Exception as e:

        return f"Error: {e}"


def ask_customer(question):

    if not question.strip():
        return "Please enter a question.", ""

    try:

        response = requests.post(
            "http://127.0.0.1:8000/customer-query",
            json={"question": question},
            timeout=120
        )

        response.raise_for_status()

        result = response.json()

        return (
            result["answer"],
            "\n\n".join(result["tool_logs"])
        )

    except Exception as e:

        return f"Error: {e}", "Check FastAPI and Ollama."


# =====================================================
# 7. GRADIO APPLICATION
# =====================================================

with gr.Blocks(title="Customer Support Assistant") as demo:

    gr.Markdown("# Customer Support Assistant")

    gr.Markdown(
        "AI FAQ Assistant using Ollama, ChromaDB and FastAPI"
    )

    with gr.Tab("Upload FAQ"):

        file = gr.File(
            label="Upload FAQ PDF",
            file_types=[".pdf"],
            type="filepath"
        )

        upload_button = gr.Button("Upload and Index")

        upload_result = gr.Textbox(
            label="Upload Status"
        )

        upload_button.click(
            upload_faq,
            inputs=file,
            outputs=upload_result
        )

    with gr.Tab("Ask Customer Support"):

        question = gr.Textbox(
            label="Enter your question",
            placeholder="What is the return policy?"
        )

        ask_button = gr.Button("Ask Assistant")

        answer = gr.Textbox(
            label="Customer Support Answer",
            lines=10
        )

        tool_logs = gr.Textbox(
            label="Tool Calls and Observations",
            lines=15
        )

        ask_button.click(
            ask_customer,
            inputs=question,
            outputs=[answer, tool_logs]
        )

    gr.Markdown("""
### Try these questions

- What is the return policy?
- How can I track my order?
- What payment methods are accepted?
- How long does delivery take?
- How can I cancel my order?
- When will I receive my refund?
""")


app = mount_gradio_app(app, demo, path="/gradio")


if __name__ == "__main__":

    import uvicorn

    uvicorn.run(
        app,
        host="127.0.0.1",
        port=8000
    )
