import streamlit as st
from PyPDF2 import PdfReader
from docx import Document
from langchain_text_splitters import CharacterTextSplitter
from sentence_transformers import SentenceTransformer
import faiss
import numpy as np
import pandas as pd 
import os
from groq import Groq
from dotenv import load_dotenv
load_dotenv()

def extract_text(file):
    text = ""

    if file.name.endswith(".pdf"):
        pdf = PdfReader(file)
        for page in pdf.pages:
            text += page.extract_text()

    elif file.name.endswith(".docx"):
        doc = Document(file)
        for para in doc.paragraphs:
            text += para.text

    elif file.name.endswith(".txt"):
        text = file.read().decode("utf-8")

    elif file.name.endswith((".xlsx", ".xls")):
        df = pd.read_excel(file)

        # Add column names
        text += "Columns: " + ", ".join(df.columns) + "\n\n"

        # Structured rows
        for _, row in df.iterrows():
            row_text = ""
            for col in df.columns:
                row_text += f"{col}: {row[col]}, "
            text += row_text + "\n"
    

    return text

def split_text(text):
    splitter = CharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=50
    )
    return splitter.split_text(text)

model = SentenceTransformer('all-MiniLM-L6-v2')

def create_embeddings(chunks):
    return model.encode(chunks)

def store_embeddings(embeddings):
    dim = embeddings.shape[1]
    index = faiss.IndexFlatL2(dim)
    index.add(embeddings)
    return index



client = Groq(api_key=os.getenv("GROQ_API_KEY"))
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
       model="llama-3.1-8b-instant",   # fast + free
        messages=[
            {"role": "user", "content": prompt}
        ]
    )

    return response.choices[0].message.content


# =========================
# STREAMLIT UI STARTS HERE
# =========================

st.title("📄 RAG File Q&A System")
# File upload
uploaded_file = st.file_uploader("Upload a file", type=["pdf", "docx", "txt","xlsx","xls"])

if uploaded_file:
    # Step 1: Extract text
    text = extract_text(uploaded_file)

    # Step 2: Split text
    chunks = split_text(text)

    # Step 3: Create embeddings
    embeddings = create_embeddings(chunks)

    # Step 4: Store in FAISS
    index = store_embeddings(np.array(embeddings))

    st.success("File processed successfully!")

    # Step 5: Ask question
    query = st.text_input("Ask a question")

    if query:
        # Step 6: Retrieve relevant chunks
        query_vector = model.encode([query])
        distances, indices = index.search(query_vector, k=2)

        results = [chunks[i] for i in indices[0]]

        # Limit context size
        context = " ".join(results[:2])
        context = context[:1500]

        # Step 7: Generate answer
        answer = generate_answer(context, query)

        st.write("### Answer:")
        st.write(answer)

