import time
from functools import lru_cache
from pydantic import BaseModel, Field
from langchain_ollama import ChatOllama

# Initialize model
llm = ChatOllama(
    model="llama3.2:1b",
    temperature=0
)

# Request validation
class SupportRequest(BaseModel):
    question: str = Field(
        min_length=3,
        max_length=500
    )

# Cache frequently asked questions
@lru_cache(maxsize=100)
def generate_answer(question):

    response = llm.invoke(question)

    return response.content


def support_application(question):

    request = SupportRequest(
        question=question
    )

    start = time.time()

    answer = generate_answer(
        request.question
    )

    latency = time.time() - start

    return {
        "question": question,
        "answer": answer,
        "latency": round(latency, 3)
    }


# First query
result1 = support_application(
    "What is artificial intelligence?"
)

print("First request:", result1)

# Repeated query
result2 = support_application(
    "What is artificial intelligence?"
)

print("Second request:", result2)