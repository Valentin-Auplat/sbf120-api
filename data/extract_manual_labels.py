import sys
import os
import pandas as pd
from  sqlalchemy.sql.expression import func
import csv
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from app.models import Chunk
from app.database import SessionLocal

# db = SessionLocal()

# # Chunks des premières pages — probablement des sommaires
# chunks_debut = db.query(Chunk).filter(Chunk.page_number < 5).limit(100)

# # Chunks des dernières pages — probablement du légal  
# chunks_fin = db.query(Chunk).filter(Chunk.page_number > db.query(func.max(Chunk.page_number)).scalar()-20).limit(100) #func.max donne le max pour une requête SQL, et scalar renvoie la valeur numérique

# with open(os.path.join(os.path.dirname(__file__), "Manuel_Labels.csv"), 'w', encoding='utf-8', newline='') as csv_file:#ATTENTION : changer le "a" en "w" et le nom du fichier quand le modèle sera opérationnel
#     writer = csv.writer(csv_file, delimiter='\t')
#     writer.writerow(['id', 'texte', 'lable'])
#     for chunk in chunks_debut:
#         writer.writerow([chunk.id, chunk.texte, ""])
#     for chunk in chunks_fin:
#         writer.writerow([chunk.id, chunk.texte, ""])

files = [
    'C:/Users/valen/Desktop/ENS 2025-2026/Info/Projets/sbf120-api/data/classification/dataDeepSeek_response.xlsx',
    'C:/Users/valen/Desktop/ENS 2025-2026/Info/Projets/sbf120-api/data/classification/Manuel_Labels.xlsx'
]

df = pd.concat(
    [pd.read_excel(f) for f in files],
    ignore_index=True)

print(df.head())

df.to_excel(os.path.abspath(os.path.join(os.path.dirname(__file__), 'classification/Merged.xlsx')), index=False, engine='openpyxl')
