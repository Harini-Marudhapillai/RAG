
from langchain_core.documents import Document
from langchain_community.retrievers import BM25Retriever
from langchain_chroma import Chroma
from langchain_ollama import OllamaEmbeddings
from sentence_transformers import CrossEncoder

# Sample banking documents
documents = [
    Document(page_content="BANK101: Home Loan interest rate starts at 8.5% per annum."),
    Document(page_content="BANK102: Home Loan applicants must have stable monthly income and a good credit score."),
    Document(page_content="BANK103: Home loans offer fixed and floating interest rates."),
    Document(page_content="BANK104: Home loan repayment period ranges from 20 to 30 years."),
    Document(page_content="BANK105: Personal Loan interest rate starts at 11% per annum."),
    Document(page_content="BANK106: Car Loan interest rate starts at 9% per annum."),
    Document(page_content="BANK107: Savings Account provides an interest rate of 3.5% per annum."),
    Document(page_content="BANK108: Credit Card offers cashback and reward points."),
    Document(page_content="BANK109: Fixed Deposit provides returns based on the investment period."),
    Document(page_content="BANK110: Education Loan provides financial assistance for higher education.")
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
    search_kwargs={"k": 5}
)

# Keyword retriever
bm25_retriever = BM25Retriever.from_documents(documents)
bm25_retriever.k = 5

# Search query
query = "Home loan interest rate"

# Retrieve results
vector_results = vector_retriever.invoke(query)
bm25_results = bm25_retriever.invoke(query)

# Semantic Search Output
print("\n========== SEMANTIC SEARCH RESULTS ==========")

for doc in vector_results:
    print(doc.page_content)

# Keyword Search Output
print("\n========== KEYWORD SEARCH RESULTS ==========")

for doc in bm25_results:
    print(doc.page_content)

# Combine results
combined_results = vector_results + bm25_results

# Remove duplicate documents
unique_results = list({
    doc.page_content: doc
    for doc in combined_results
}.values())

# Initialize CrossEncoder reranker
reranker = CrossEncoder(
    "cross-encoder/ms-marco-MiniLM-L-6-v2"
)

# Create query-document pairs
pairs = [
    [query, doc.page_content]
    for doc in unique_results
]

# Calculate relevance scores
scores = reranker.predict(pairs)

# Rank documents by score
reranked_results = sorted(
    zip(unique_results, scores),
    key=lambda x: x[1],
    reverse=True
)

# Reranked Output
print("\n========== RERANKED SEARCH RESULTS ==========")

for doc, score in reranked_results[:3]:
    print(doc.page_content)
    print("Relevance Score:", round(float(score), 4))
    print("-" * 50)
