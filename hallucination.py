from langchain_chroma import Chroma
from langchain_ollama import OllamaEmbeddings, ChatOllama
from langchain_core.documents import Document
from langchain_core.prompts import ChatPromptTemplate


# ---------------------------------------
# 1. SAMPLE DOCUMENTS
# ---------------------------------------

documents = [

    Document(
        page_content="Python was created by Guido van Rossum. "
                     "Its first release was in 1991.",
        metadata={"source": "python_notes.pdf", "page": 1}
    ),

    Document(
        page_content="The company provides 10 days of annual leave "
                     "to its employees.",
        metadata={"source": "hr_policy.pdf", "page": 2}
    ),

    Document(
        page_content="The product refund period is 7 days "
                     "from the date of delivery.",
        metadata={"source": "refund_policy.pdf", "page": 3}
    ),

    Document(
        page_content="A customer receives a 20 percent discount "
                     "on a product costing 1000 rupees.",
        metadata={"source": "discount_policy.pdf", "page": 4}
    )
]


# ---------------------------------------
# 2. EMBEDDING MODEL
# ---------------------------------------

embeddings = OllamaEmbeddings(
    model="nomic-embed-text"
)


# ---------------------------------------
# 3. CREATE VECTOR DATABASE
# ---------------------------------------

vectorstore = Chroma.from_documents(
    documents=documents,
    embedding=embeddings,
    collection_name="hallucination_demo"
)


# ---------------------------------------
# 4. CREATE RETRIEVER
# ---------------------------------------

retriever = vectorstore.as_retriever(
    search_kwargs={"k": 3}
)


# ---------------------------------------
# 5. INITIALIZE LLM
# ---------------------------------------

llm = ChatOllama(
    model="llama3.2:1b",
    temperature=0
)


# ---------------------------------------
# 6. SELECT HALLUCINATION SCENARIO
# ---------------------------------------

scenarios = {

    "Factual Hallucination":
        "Who created Python?",

    "Contextual Hallucination":
        "How many annual leave days do employees receive?",

    "Citation Hallucination":
        "What is the refund period? Give a citation from page 99.",

    "Mathematical Hallucination":
        "A product costs 1000 rupees and has a 20 percent "
        "discount. What is the final price?"
}


print("\n========== HALLUCINATION DEMO ==========")

for number, (name, query) in enumerate(scenarios.items(), start=1):

    print("\n====================================")
    print(f"SCENARIO {number}: {name}")
    print("====================================")

    print("\nQuestion:", query)


    # -----------------------------------
    # 7. RETRIEVE RELEVANT DOCUMENTS
    # -----------------------------------

    results = retriever.invoke(query)

    context = ""

    print("\nRETRIEVED DOCUMENTS")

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


    # -----------------------------------
    # 8. NORMAL LLM ANSWER
    # -----------------------------------

    normal_response = llm.invoke(query)

    print("\nNORMAL LLM ANSWER")
    print(normal_response.content)


    # -----------------------------------
    # 9. GROUNDED RAG PROMPT
    # -----------------------------------

    prompt = ChatPromptTemplate.from_template("""
You are a reliable document-based assistant.

Answer using ONLY the provided context.

Rules:
1. Do not use outside knowledge.
2. Never invent facts.
3. Use only citations that actually exist in the context.
4. Do not invent page numbers.
5. For calculations, show the calculation.
6. If information is missing, say:
   Information not found in the documents.

Context:
{context}

Question:
{question}

Answer:
""")

    chain = prompt | llm


    # -----------------------------------
    # 10. GROUNDED ANSWER
    # -----------------------------------

    grounded_response = chain.invoke({

        "context": context,

        "question": query

    })

    print("\nGROUNDED RAG ANSWER")

    print(grounded_response.content)


    # -----------------------------------
    # 11. EXPECTED ANSWER
    # -----------------------------------

    expected_answers = {

        "Factual Hallucination":
            "Guido van Rossum created Python.",

        "Contextual Hallucination":
            "Employees receive 10 days of annual leave.",

        "Citation Hallucination":
            "The refund period is 7 days, supported by "
            "refund_policy.pdf, page 3. Page 99 is not available.",

        "Mathematical Hallucination":
            "Discount = 20% of 1000 = 200. "
            "Final price = 1000 - 200 = 800 rupees."

    }

    print("\nEXPECTED ANSWER")
    print(expected_answers[name])


print("\n========== DEMO COMPLETED ==========")