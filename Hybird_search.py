from langchain_core.documents import Document
from langchain_community.retrievers import BM25Retriever
from langchain_chroma import Chroma
from langchain_ollama import OllamaEmbeddings

# Sample documents
documents = [
    Document(page_content="EMP10245 Rahul works as a Technical Trainer."),
    Document(page_content="EMP10246 Priya works as a Data Scientist."),
    Document(page_content="Python is used for application development."),
    Document(page_content="Machine learning uses algorithms to learn patterns.")
]

# Initialize embeddings
embeddings = OllamaEmbeddings(
    model="nomic-embed-text"
)

# Vector database
vectorstore = Chroma.from_documents(
    documents=documents,
    embedding=embeddings
)

# Semantic retriever
vector_retriever = vectorstore.as_retriever(
    search_kwargs={"k": 3}
)

# Keyword retriever
bm25_retriever = BM25Retriever.from_documents(
    documents
)
bm25_retriever.k = 3

query = "What is the designation of EMP10245?"

# Retrieve results
vector_results = vector_retriever.invoke(query)
bm25_results = bm25_retriever.invoke(query)

print("\nVECTOR SEARCH RESULTS")
for doc in vector_results:
    print(doc.page_content)

print("\nBM25 SEARCH RESULTS")
for doc in bm25_results:
    print(doc.page_content)