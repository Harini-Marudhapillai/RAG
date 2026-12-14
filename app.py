import pdfplumber
import gradio as gr

from langchain_text_splitters import CharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_ollama import OllamaEmbeddings, ChatOllama

# Update this if your installed Ollama model tag is different.
EMBEDDING_MODEL = "nomic-embed-text"
LLM_MODEL = "llama3.1"

db = None

embeddings = OllamaEmbeddings(model=EMBEDDING_MODEL)
llm = ChatOllama(model=LLM_MODEL, temperature=0)


def extract_text(pdf_file):
    """Extract text from up to the first five PDF pages."""
    text_parts = []
    with pdfplumber.open(pdf_file) as pdf:
        for page in pdf.pages[:5]:
            page_text = page.extract_text()
            if page_text:
                text_parts.append(page_text)
    return "\n".join(text_parts)


def create_db(text):
    global db

    if not text.strip():
        return "No readable text found in the PDF."

    splitter = CharacterTextSplitter(
        separator="\n",
        chunk_size=500,
        chunk_overlap=50,
        length_function=len,
    )
    chunks = splitter.split_text(text)

    if not chunks:
        return "No chunks were generated from the PDF."

    db = FAISS.from_texts(chunks, embeddings)
    return f"Successfully stored {len(chunks)} chunks in FAISS."


def process_file(file_path):
    global db
    db = None

    if not file_path:
        return "Please upload a PDF first."

    try:
        extracted_text = extract_text(file_path)
        return create_db(extracted_text)
    except Exception as exc:
        return f"Error processing PDF: {exc}"


def ask_ai(question):
    if db is None:
        return "Please upload and process a PDF first."

    if not question or not question.strip():
        return "Please enter a question."

    try:
        retrieved_docs = db.similarity_search(question, k=3)
        context = "\n\n".join(doc.page_content for doc in retrieved_docs)

        prompt = f"""You are a helpful PDF assistant.
Answer using only the context below.
If the answer is not present in the context, say:
"Not found in document."

Context:
{context}

Question:
{question}

Answer:"""

        response = llm.invoke(prompt)
        return response.content
    except Exception as exc:
        return (
            f"Error querying Ollama: {exc}\n\n"
            "Check that Ollama is running and that both required models "
            "are installed using `ollama list`."
        )


with gr.Blocks(title="Ollama PDF RAG Assistant") as app:
    gr.Markdown("# PDF RAG Assistant using Ollama")
    gr.Markdown(
        f"**Embedding:** `{EMBEDDING_MODEL}` | "
        f"**LLM:** `{LLM_MODEL}` | **Vector store:** FAISS"
    )

    pdf = gr.File(
        label="Upload PDF",
        file_types=[".pdf"],
        type="filepath",
    )
    process_btn = gr.Button("Process PDF", variant="primary")
    status = gr.Textbox(label="Processing status", interactive=False)

    question = gr.Textbox(
        label="Ask a question",
        placeholder="Ask something about the uploaded PDF...",
    )
    ask_btn = gr.Button("Ask AI")
    answer = gr.Textbox(label="Answer", lines=10, interactive=False)

    process_btn.click(process_file, inputs=pdf, outputs=status)
    ask_btn.click(ask_ai, inputs=question, outputs=answer)
    question.submit(ask_ai, inputs=question, outputs=answer)


if __name__ == "__main__":
    app.launch()
