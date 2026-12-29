from langchain_chroma import Chroma
from langchain_ollama import OllamaEmbeddings, ChatOllama
from langchain_core.documents import Document
from langchain_core.prompts import ChatPromptTemplate

# 1. Sample documents with source metadata
documents = [
    Document(
        page_content="RAG stands for Retrieval Augmented Generation.",
        metadata={"source": "rag_notes.pdf", "page": 1}
    ),
    Document(
        page_content="RAG combines external knowledge with large language models.",
        metadata={"source": "rag_notes.pdf", "page": 2}
    ),
    Document(
        page_content="Vector databases store embeddings and support similarity search.",
        metadata={"source": "vector_notes.pdf", "page": 3}
    ),
    Document(
        page_content="RAG helps ground LLM answers in retrieved information.",
        metadata={"source": "rag_notes.pdf", "page": 4}
    ),
    Document(
        page_content="Embeddings represent text as numerical vectors.",
        metadata={"source": "embedding_notes.pdf", "page": 5}
    )
]

# 2. Embedding model
embeddings = OllamaEmbeddings(
    model="nomic-embed-text"
)

# 3. Create vector database
vectorstore = Chroma.from_documents(
    documents=documents,
    embedding=embeddings
)

# 4. Create retriever
retriever = vectorstore.as_retriever(
    search_kwargs={"k": 3}
)

# 5. Initialize LLM
llm = ChatOllama(
    model="llama3.2:1b",
    temperature=0
)

# 6. User question
query = "What is RAG and how does it work?"

# 7. Retrieve relevant documents
results = retriever.invoke(query)

print("\nRETRIEVED DOCUMENTS")

# 8. Prepare context with citations
context = ""

for i, doc in enumerate(results, start=1):

    source = doc.metadata["source"]
    page = doc.metadata["page"]

    context += f"""
    [{i}]
    Content: {doc.page_content}
    Source: {source}
    Page: {page}
    """

    print(f"\n[{i}] {doc.page_content}")
    print(f"Source: {source}, Page: {page}")

# 9. Grounded prompt
prompt = ChatPromptTemplate.from_template("""
You are a helpful RAG assistant.

Answer the question using ONLY the
provided context.

Rules:
1. Do not use outside knowledge.
2. Do not invent information.
3. Include citations like [1], [2].
4. Use only the available source references.
5. If the answer is unavailable, say:
   "Information not found in the documents."

Context:
{context}

Question:
{question}

Answer with citations:
""")

# 10. Generate grounded answer
chain = prompt | llm

response = chain.invoke({
    "context": context,
    "question": query
})

print("\nGROUNDED ANSWER")
print(response.content)