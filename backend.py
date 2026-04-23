import os
from dotenv import load_dotenv
load_dotenv()

from langchain_community.document_loaders import TextLoader
from langchain_text_splitters import CharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_groq import ChatGroq
from langchain_community.embeddings import HuggingFaceEmbeddings


# 🔹 Load code files
def load_code_files(path):
    documents = []

    for root, _, files in os.walk(path):
        for file in files:
            if file.endswith((".py", ".js", ".ts", ".jsx")):
                try:
                    file_path = os.path.join(root, file)
                    loader = TextLoader(file_path, encoding="utf-8")
                    documents.extend(loader.load())
                except:
                    pass

    return documents


# 🔹 Process repo (RAG setup)
def process_repo(path):
    documents = load_code_files(path)

    splitter = CharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200
    )

    docs = splitter.split_documents(documents)

    embeddings = HuggingFaceEmbeddings(
        model_name="all-MiniLM-L6-v2"
    )

    db = FAISS.from_documents(docs, embeddings)

    return db


# 🔹 Ask question (chat)
def ask_question(db, query):
    retriever = db.as_retriever()

    llm = ChatGroq(
        groq_api_key=os.getenv("GROQ_API_KEY"),
         model_name="llama-3.1-8b-instant"
    )

    docs = retriever.invoke(query)

    context = "\n".join([doc.page_content for doc in docs])

    prompt = f"""
You are an AI assistant that explains code in simple terms.

Context:
{context}

Question:
{query}

Give a clear and simple answer.
"""

    response = llm.invoke(prompt)

    return response.content


# 🔥 NEW: Auto Summary Feature
def generate_summary(db):
    retriever = db.as_retriever()

    llm = ChatGroq(
        groq_api_key=os.getenv("GROQ_API_KEY"),
        model_name="llama-3.1-8b-instant"
    )

    docs = retriever.invoke("Explain this project")

    context = "\n".join([doc.page_content for doc in docs])

    prompt = f"""
You are an AI that analyzes codebases.

Based on the code below, give:

1. Project Summary (what it does)
2. Tech Stack used
3. Important files and their purpose

Context:
{context}

Keep it short, simple and structured.
"""

    response = llm.invoke(prompt)

    return response.content