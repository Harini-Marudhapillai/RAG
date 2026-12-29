from langchain_chroma import Chroma
from langchain_ollama import OllamaEmbeddings, ChatOllama
from langchain_core.documents import Document

# Sample banking documents
documents = [
    Document(page_content="BANK101: To open a savings account, visit the nearest bank branch or apply online."),
    Document(page_content="BANK102: Customers must submit Aadhaar card, PAN card, and passport-size photographs."),
    Document(page_content="BANK103: Applicants must complete the account opening form with personal details."),
    Document(page_content="BANK104: A minimum initial deposit may be required depending on the savings account type."),
    Document(page_content="BANK105: After verification, the bank provides an account number and passbook."),
    Document(page_content="BANK106: Customers can activate mobile banking using their registered mobile number."),
    Document(page_content="BANK107: Savings accounts provide interest on the deposited balance."),
    Document(page_content="BANK108: Customers can check their account balance through ATM, mobile banking, or internet banking.")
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

query = "How can I open a savings account?"

# Retrieve documents using multiple queries
results = retriever.invoke(query)

print("\nMULTI QUERY RESULTS")

for i, doc in enumerate(results):
    print(f"\nDocument {i+1}")
    print(doc.page_content)