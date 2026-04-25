import requests
import os
from dotenv import load_dotenv
from huggingface_hub import HfApi, login
import time
import sys
os.chdir(r"C:/Users/valen/Desktop/ENS 2025-2026/Info/Projets/sbf120-api")
sys.path.append(r"C:/Users/valen/Desktop/ENS 2025-2026/Info/Projets/sbf120-api")
from app.database import SessionLocal
from app.models import Documents

load_dotenv()
login(token=os.getenv("HF_TOKEN"))

api = HfApi()

db = SessionLocal()

for i in db.query(Documents).all():
    response = requests.get(i.url_source).content
    with open(f'C:/Users/valen/Desktop/ENS 2025-2026/Info/Projets/sbf120-api/data/temp/{i.ticker}_{i.type_document}_{i.annee}.pdf', 'wb') as f:
        f.write(response)
    for attempt in range(3):
        try:
            api.upload_file(
            path_or_fileobj=f"C:/Users/valen/Desktop/ENS 2025-2026/Info/Projets/sbf120-api/data/temp/{i.ticker}_{i.type_document}_{i.annee}.pdf",
            path_in_repo=f"{i.ticker}_{i.type_document}_{i.annee}.pdf",
            repo_id="V4dl/sbf120-pdfs",
            repo_type="dataset",
            )
            break
        except Exception as e:
            print(f'Tentative {attempt+1} échouée : {e}')
            time.sleep(2)
    os.remove(f'C:/Users/valen/Desktop/ENS 2025-2026/Info/Projets/sbf120-api/data/temp/{i.ticker}_{i.type_document}_{i.annee}.pdf')
    time.sleep(5)

db.close()