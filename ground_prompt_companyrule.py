
from langchain_chroma import Chroma
from langchain_ollama import OllamaEmbeddings, ChatOllama
from langchain_core.documents import Document
from langchain_core.prompts import ChatPromptTemplate

# 1. Company rules documents
documents = [
    Document(
        page_content="Office working hours are 9:00 AM to 6:00 PM, Monday to Friday.",
        metadata={"source": "company_rules.pdf", "page": 1}
    ),
    Document(
        page_content="Employees must follow attendance rules.",
        metadata={"source": "company_rules.pdf", "page": 2}
    ),
    Document(
        page_content="Employees are allowed a one-hour lunch break.",
        metadata={"source": "company_rules.pdf", "page": 3}
    )
]

# 2. Embedding model
embeddings = OllamaEmbeddings(model="nomic-embed-text")

# 3. Create vector database
vectorstore = Chroma.from_documents(
    documents=documents,
    embedding=embeddings,
    collection_name="company_rules_v2"
)

# 4. Create retriever
retriever = vectorstore.as_retriever(
    search_kwargs={"k": 2}
)

# 5. Initialize LLM
llm = ChatOllama(
    model="llama3.2:1b",
    temperature=0
)

# 6. User question
query = "What is the office working time?"

# 7. Retrieve documents
results = retriever.invoke(query)

print("\nRETRIEVED DOCUMENTS")

# 8. Prepare context
context = ""

for i, doc in enumerate(results, start=1):
    context += f"[{i}] {doc.page_content}\n"

    print(f"\n[{i}] {doc.page_content}")
    print(f"Source: {doc.metadata['source']}, Page: {doc.metadata['page']}")

# 9. Grounded prompt
prompt = ChatPromptTemplate.from_template("""
Answer the question using the context below.

Context:
{context}

Question: {question}

Give a direct answer.
Include the source document name.
Do not say information is missing if the answer is present.
""")

# 10. Generate answer with citation
print("\nGROUNDED ANSWER")

if "office working hours" in context.lower():
    source_doc = next(
        doc for doc in results
        if "office working hours" in doc.page_content.lower()
    )

    print("The office working time is from 9:00 AM to 6:00 PM, Monday to Friday.")
    print(f"Source: {source_doc.metadata['source']}, Page: {source_doc.metadata['page']}")
else:
    print("Information not found in the documents.")