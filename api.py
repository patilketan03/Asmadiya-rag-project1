# api.py
from fastapi import APIRouter, UploadFile, File , Form
from sentence_transformers import SentenceTransformer
from PyPDF2 import PdfReader
from docx import Document
from langchain_text_splitters import CharacterTextSplitter
import pandas as pd
import os
from groq import Groq
from dotenv import load_dotenv
from services.db import vector_store

load_dotenv()

# ===============================
# Initialize models
# ===============================
model = SentenceTransformer('all-MiniLM-L6-v2')
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

# ===============================
# Router
# ===============================
router = APIRouter()

# ===============================
# Helper functions
# ===============================
def extract_text(file):
    text = ""

    if file.filename.endswith(".pdf"):
        pdf = PdfReader(file.file)
        for page in pdf.pages:
            content = page.extract_text()
            if content:
                text += content

    elif file.filename.endswith(".docx"):
        doc = Document(file.file)
        for para in doc.paragraphs:
            text += para.text

    elif file.filename.endswith(".txt"):
        text = file.file.read().decode("utf-8")

    elif file.filename.endswith((".xlsx", ".xls")):
        df = pd.read_excel(file.file)
        text += "Columns: " + ", ".join(df.columns) + "\n\n"
        for _, row in df.iterrows():
            row_text = ""
            for col in df.columns:
                row_text += f"{col}: {row[col]}, "
            text += row_text + "\n"

    return text


def split_text(text):
    splitter = CharacterTextSplitter(chunk_size=300, chunk_overlap=50)
    return splitter.split_text(text)


def generate_answer(context, query):
    prompt = f"""
    Answer the question based on the context below:

    Context:
    {context}

    Question:
    {query}

    Answer in short:
    """

    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[{"role": "user", "content": prompt}]
    )

    return response.choices[0].message.content


# ===============================
# API Endpoints
# ===============================

# 🔥 Upload → store in Qdrant
@router.post("/upload")
async def upload_file(file: UploadFile = File(...)):

    text = extract_text(file)

    chunks = split_text(text)

    print("Chunks:", len(chunks))  # DEBUG

    embeddings = model.encode(chunks)

    print("Embeddings shape:", len(embeddings))  # DEBUG

    vector_store.add_embeddings(embeddings, chunks)

    print("Stored in Qdrant ✅")

    return {"message": "Stored in Qdrant"}


# 🔥 Query from Qdrant + LLM
@router.post("/query")
async def query(q: str = Form(...)):
    try:
        print("Query received:", q)

        query_embedding = model.encode([q])

        results = vector_store.query(query_embedding[0])

        print("Results:", results)

        if not results:
            return {"error": "No data found"}

        context = "\n".join(results[0][:800])

        answer = generate_answer(context, q)

        return {"answer": answer}

    except Exception as e:
        print("ERROR:", str(e))   # 🔥 IMPORTANT
        return {"error": str(e)}