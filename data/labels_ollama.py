import requests
import json
from  sqlalchemy.sql.expression import func
import csv
import os
import re
from tqdm import tqdm #Pour afficher la barre de progression
import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from app.database import SessionLocal, engine
from app.models import Chunk
from app.classifier import classifier_chunk

db = SessionLocal()
query = db.query(Chunk)
origin = query.order_by(func.random()).limit(500) #Pour sélectionner les 500 premiers chunks ordonnés aléatoirement
#TEMPORAIRE : on va faire de l'APPRENTISSAGE ACTIF
#On va recueillir 500 chunks au hasard et faire tourner le modèle classifier dessus
#On ne conservera que les labels sommaire et legal parce qu'on manque de données dessus pour entrainer classifier
#On les renvoie à DeepSeek pour qu'il les labélise
#Puis à l'extérieur on concatène au CSV existant et on ré-entraîne la random forest de classifier
chunks_cibles = [c for c in origin if classifier_chunk(c.texte)[0] in ["sommaire", "legal"]]
for c in chunks_cibles:
    print(c.texte, classifier_chunk(c.texte)[0])

# if __name__ == "__main__":#doit tout englober

#     with open(f"{os.path.join(os.path.dirname(__file__))}DeepSeek_response_2.csv", 'a', encoding='utf-8', newline='') as csv_file:#ATTENTION : changer le "a" en "w" et le nom du fichier quand le modèle sera opérationnel
#         writer = csv.writer(csv_file, delimiter=',')
#         writer.writerow(['id', 'texte', 'lable'])

#         for chunk in tqdm(chunks_cibles, total=len(chunks_cibles)): #ATTENTION: modifier en origin quand le modèle sera complet
#             #Prompt
#             prompt = (
#                 "You are a document classifier. Your task is to classify text chunks extracted from annual reports of CAC 40 companies.\n\n"
#                 "Classify the following text into exactly one of these five categories:\n"
#                 "- narratif: strategic or descriptive prose written for investors. Long sentences, qualitative language, few numbers. Topics: strategy, vision, markets, competitive positioning, outlook.\n"
#                 "- financier: dense with numbers, percentages, financial metrics. Includes tables, results summaries, KPIs, revenue figures, EBITDA, margins.\n"
#                 "- legal: standardized legal or regulatory language. References to laws, articles, compliance obligations, audit procedures, statutory requirements.\n"
#                 "- sommaire: table of contents or section index. Short lines, numbered or bulleted entries, page numbers.\n"
#                 "- autre: none of the above. Includes garbled text, image captions, headers, footers, or incoherent extractions.\n\n"
#                 "IMPORTANT RULES:\n"
#                 "- If the text contains mostly numbers and financial terms, choose 'financier' even if it also contains some narrative sentences.\n"
#                 "- If the text is clearly strategic prose with few numbers, choose 'narratif' even if it mentions financial results.\n"
#                 "- If the text starts mid-sentence or mid-word but is otherwise readable and strategic, still classify it as 'narratif' or 'financier'.\n"
#                 "- Only use 'autre' if the text is truly unclassifiable.\n"
#                 "- Respond with exactly one word. No explanation. No punctuation.\n\n"
#                 "Examples:\n"
#                 "Text: 'LVMH is the only group that operates simultaneously, through its Maisons, in all the following major luxury sectors. This business group focuses on growth in high-end market segments through a powerful, agile international distribution network. LVMH is the world leader in cognac, with Hennessy, and in champagne, with an outstanding portfolio of brands.'\nCategory: narratif\n\n"
#                 "Text: 'France 127 9.0 7.1 138.4 9.1 6.6 140.8 8.6 6.1 Export 172 59.4 34.6 187.5 64.4 34.3 180.0 60.4 33.6 Total 299 68.4 22.9 325.9 73.4 22.5 320.8 69.0 21.5'\nCategory: financier\n\n"
#                 "Text: 'We also provide the Performance Audit Committee with the declaration provided for in Article 6 of Regulation (EU) No. 537/2014, confirming our independence within the meaning of the rules applicable in France such as they are set out in particular by Articles L. 821-27 to L. 821-34 of the French Commercial Code.'\nCategory: legal\n\n"
#                 "Text: '1.\tWINES AND SPIRITS\t14\n1.1\tChampagne and Wines\t14\n1.2\tCognac and Spirits\t16\n2.\tFASHION AND LEATHER GOODS\t19\n2.1\tThe brands of the Fashion and Leather Goods business group\t19'\nCategory: sommaire\n\n"
#                 "Text: 'loud, est devenu un partenaire stratégique clé pour la souveraineté et la confiance, deux facteurs majeurs de différenciation pour nos clients. En 2023, nous avons enregistré une croissance du chiffr'\nCategory: narratif\n\n"
#                 "Text: '\x00\x00\x00 Figure 3.2 \x00\x00\x00'\nCategory: autre\n\n"
#                 f"Text: '{chunk}'\nCategory:"
#             )
#             data = {            
#                 "model": "deepseek-r1",
#                 "messages": [{"role": "user", "content": prompt}],
#                 "stream": False
#             }
#             url = "http://localhost:11434/api/chat"
#             response = requests.post(url, json=data)
#             response_json = json.loads(response.text)
#             ai_reply = response_json["message"]["content"]
#             print(f"[{chunk.id}] {ai_reply}")

#             ai_reply = re.sub(r'<think>.*?</think>', '', ai_reply, flags=re.DOTALL).strip().lower() #Pour retirer la pensée de DeepSeek dans la réponse

#             writer.writerow([chunk.id, chunk.texte, ai_reply])

#             print(ai_reply)
