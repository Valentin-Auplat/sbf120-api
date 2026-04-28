from sentence_transformers import SentenceTransformer
import os
import chromadb

model = SentenceTransformer("all-MiniLM-L6-v2")

chroma_client = chromadb.PersistentClient(
    path=os.path.join(os.path.dirname(__file__), '..', 'data')
)
collection = chroma_client.get_or_create_collection(name='sbf120_chunks')
