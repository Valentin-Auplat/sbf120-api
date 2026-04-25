import pandas as pd
import numpy as np
import requests
import io
import os
import xlrd
import olefile
from pypdf import PdfReader
import sys
os.chdir(r"C:/Users/valen/Desktop/ENS 2025-2026/Info/Projets/sbf120-api")
sys.path.append(r"C:/Users/valen/Desktop/ENS 2025-2026/Info/Projets/sbf120-api")
from app.models import Entreprise, Documents
from app.database import SessionLocal, engine, Base


Base.metadata.create_all(bind=engine)

content = requests.get(
    "https://live.euronext.com/en/ajax/related-instruments-off-canvas-content/getFullDownloadAjax/indices/FR0003999481-XPAR/securities3?ewl_title=SBF+120"
).content

ole = olefile.OleFileIO(io.BytesIO(content))
workbook_stream = ole.openstream('Workbook').read()
book = xlrd.open_workbook(file_contents=workbook_stream)
sheet = book.sheet_by_index(0)

ticker = sheet.col_values(0, 3)
nom = sheet.col_values(1, 3)

entreprise = []
for i in range(len(ticker)):
    entreprise.append({"ticker": ticker[i], "nom": nom[i]})

db = SessionLocal()

db.query(Documents).delete()
db.query(Entreprise).delete()

for i in range(len(entreprise)):
    obj = Entreprise(ticker=entreprise[i].get('ticker'), nom=entreprise[i].get('nom'), secteur=None)
    db.add(obj)


#Recherche des URL des documents
tickers = ["MC", "TTE", "AIR", "AM", "ENGI"]
url = ["https://urd.lvmh.com/en/urd-2023-va_vdef.pdf", "https://totalenergies.com/system/files/documents/2024-03/totalenergies_document-enregistrement-universel-2023_2023_fr_pdf.pdf", "https://www.airbus.com/sites/g/files/jlcbta136/files/2024-03/Airbus-Annual-Report-2023.pdf", "https://ml-eu.globenewswire.com/Resource/Download/5ea1b703-7d1d-4c59-b898-4fe1264eb7bf", "https://www.engie.com/sites/default/files/assets/documents/2024-03/ENG_URD2023_FR_VMEL_24-03-08.pdf"]

for i in range(len(url)):
    object = Documents(ticker=tickers[i], type_document="rapport_annuel", annee=2023, nombre_de_pages=None, url_source=url[i])
    db.add(object)

db.commit()



#Boucle d'upload des documents sur Hugging Face
from dotenv import load_dotenv
from huggingface_hub import HfApi, login
import time

load_dotenv()
login(token=os.getenv("HF_TOKEN"))

api = HfApi()

db = SessionLocal()

for i in db.query(Documents).all():
    filepath = f"C:/Users/valen/Desktop/ENS 2025-2026/Info/Projets/sbf120-api/data/temp/{i.ticker}_{i.type_document}_{i.annee}.pdf"
    response = requests.get(i.url_source).content
    with open(filepath, 'wb') as f:
        f.write(response)
    
    reader = PdfReader(filepath)
    i.nombre_de_pages = len(reader.pages)
    db.commit()

    for attempt in range(3):
        try:
            api.upload_file(
            path_or_fileobj=filepath,
            path_in_repo=f"{i.ticker}_{i.type_document}_{i.annee}.pdf",
            repo_id="V4dl/sbf120-pdfs",
            repo_type="dataset",
            )
            break
        except Exception as e:
            print(f'Tentative {attempt+1} échouée : {e}')
            time.sleep(2)
    os.remove(filepath)
    time.sleep(5)

db.close()