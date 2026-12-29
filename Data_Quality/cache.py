from functools import lru_cache
import time

@lru_cache(maxsize=100)

def get_answer(question):

    print("Calling LLM...")

    time.sleep(2)  # Simulate LLM processing

    return f"Answer for: {question}"


# First request
start = time.time()

print(get_answer("What is RAG?"))

print("Time:", time.time() - start)


# Second request
start = time.time()

print(get_answer("What is RAG?"))

print("Time:", time.time() - start)