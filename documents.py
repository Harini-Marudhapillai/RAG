from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_ollama import OllamaEmbeddings

PERSIST_DIRECTORY = "./chroma_db"

def create_vector_database():
    embeddings = OllamaEmbeddings(model="nomic-embed-text")

    documents = [
        Document(page_content=(
            "Company Leave Policy: Employees receive 20 days of paid leave "
            "annually. Employees must apply for leave through the HR portal. "
            "Sick leave requires medical documentation when applicable."
        )),
        Document(page_content=(
            "Work From Home Policy: Employees can work from home two days "
            "per week. Manager approval is required before working remotely."
        )),
        Document(page_content=(
            "Employee Attendance Policy: Employees should work 8 hours per day. "
            "Office working hours are 9 AM to 6 PM."
        )),
    ]

    Chroma.from_documents(
        documents=documents,
        embedding=embeddings,
        persist_directory=PERSIST_DIRECTORY,
    )
    print("Vector database created in ./chroma_db")

if __name__ == "__main__":
    create_vector_database()
