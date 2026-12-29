from langchain_chroma import Chroma
from langchain_ollama import OllamaEmbeddings, ChatOllama
from langchain_core.documents import Document

# Sample documents
documents = [
    Document(page_content="RAG stands for Retrieval Augmented Generation."),
    Document(page_content="RAG combines external knowledge with large language models."),
    Document(page_content="Vector databases store embeddings and support similarity search."),
    Document(page_content="RAG helps ground LLM answers in retrieved information."),
    Document(page_content="Embeddings represent text as numerical vectors.")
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

# Create retriever
base_retriever = vectorstore.as_retriever(
    search_kwargs={"k": 2}
)

# Initialize local LLM
llm = ChatOllama(
    model="llama3.2:1b",
    temperature=0
)

# Multi-query retriever
from langchain_classic.retrievers import MultiQueryRetriever

retriever = MultiQueryRetriever.from_llm(
    retriever=base_retriever,
    llm=llm
)

query = "What is RAG and how does it work?"

# Retrieve documents using multiple queries
results = retriever.invoke(query)

print("\nMULTI QUERY RESULTS")

for i, doc in enumerate(results):
    print(f"\nDocument {i+1}")
    print(doc.page_content)