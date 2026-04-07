# services/embeddings.py
from sentence_transformers import SentenceTransformer
import numpy as np

# Load model once
model = SentenceTransformer('all-MiniLM-L6-v2')

def create_embeddings(chunks):
    """
    Input: List of text chunks
    Output: Numpy array of embeddings
    """
    embeddings = model.encode(chunks)
    return np.array(embeddings)