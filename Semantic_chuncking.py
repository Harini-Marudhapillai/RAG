

from langchain_experimental.text_splitter import SemanticChunker
from langchain_ollama import OllamaEmbeddings

# Initialize embedding model
embeddings = OllamaEmbeddings(
    model="nomic-embed-text"
)

# Initialize semantic chunker
splitter = SemanticChunker(
    embeddings,
    breakpoint_threshold_type="percentile",
    breakpoint_threshold_amount=90
)

text = """
Python is a programming language.
Python supports object-oriented programming.
Python supports functional programming.

Machine learning uses algorithms to learn patterns from data.
Machine learning is used for prediction and classification.

Deep learning uses artificial neural networks.
CNNs are commonly used for image classification.
"""

# Generate semantic chunks
chunks = splitter.create_documents([text])

for i, chunk in enumerate(chunks):
    print(f"\nChunk {i+1}")
    print(chunk.page_content)