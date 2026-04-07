# main.py
from fastapi import FastAPI
from api import router

app = FastAPI(title="RAG File Q&A API")

app.include_router(router)