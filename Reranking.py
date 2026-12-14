from sentence_transformers import CrossEncoder
from langchain_core.documents import Document
from langchain_chroma import Chroma
from langchain_ollama import OllamaEmbeddings

# Sample documents
documents = [
    Document(page_content="Python is a programming language."),
    Document(page_content="Python developers design and maintain applications."),
    Document(page_content="Python installation requires downloading the interpreter."),
    Document(page_content="Python developers write code, test applications and debug programs."),
    Document(page_content="Python was created by Guido van Rossum.")
]

# Embedding model
embeddings = OllamaEmbeddings(
    model="nomic-embed-text"
)

# Create vector database
vectorstore = Chroma.from_documents(
    documents=documents,
    embedding=embeddings
)

# Retrieve top 5 candidates
retriever = vectorstore.as_retriever(
    search_kwargs={"k": 5}
)

query = "What are the responsibilities of a Python developer?"

retrieved_docs = retriever.invoke(query)

# Load Cross Encoder
reranker = CrossEncoder(
    "BAAI/bge-reranker-base"
)

# Create query-document pairs
pairs = [
    [query, doc.page_content]
    for doc in retrieved_docs
]

# Calculate relevance scores
scores = reranker.predict(pairs)

# Combine scores and documents
ranked_results = sorted(
    zip(scores, retrieved_docs),
    key=lambda x: x[0],
    reverse=True
)

print("\nRERANKED DOCUMENTS")

for score, doc in ranked_results:
    print("\nScore:", round(float(score), 4))
    print("Content:", doc.page_content)