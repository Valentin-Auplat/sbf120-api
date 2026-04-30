import sys
import chromadb
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from app.models import Documents, Chunk
from app.database import SessionLocal
from app.ml import collection, model, chroma_client

db = SessionLocal()

#On supprime tous les éléments de la base Chunks, et on commit
db.query(Chunk).delete()
db.commit()

#Supprimer et recréer la collection ChromaDB
chroma_client.delete_collection(name="sbf120_chunks")
chroma_client.get_or_create_collection(name="sbf120_chunks")