# app.py
import streamlit as st
import requests

API_URL = "http://127.0.0.1:8000"

st.title("📄 RAG File Q&A System")

# ----------------------
# Step 1: Upload a file
# ----------------------
uploaded_file = st.file_uploader(
    "Upload a file", type=["pdf", "docx", "txt", "xlsx", "xls", "csv"]
)

if uploaded_file:
    files = {"file": (uploaded_file.name, uploaded_file.getvalue())}

    response = requests.post(f"{API_URL}/upload", files=files)  # ✅ FIXED

    if response.status_code == 200:
        st.success("File processed successfully!")
        st.write(response.json())
    else:
        st.error("Failed to process file.")

# ----------------------
# Step 2: Ask a question
# ----------------------
query = st.text_input("Ask a question")

if query:
    response = requests.post(
        f"{API_URL}/query",
        data={"q": query}
    )

    print("STATUS:", response.status_code)
    print("RESPONSE:", response.text)   # 🔥 ADD THIS

    if response.status_code == 200:
        result = response.json()

        if "answer" in result:
            st.write("### Answer:")
            st.write(result["answer"])
        else:
            st.write(result)
    else:
        st.error(response.text)   # 🔥 SHOW REAL ERROR