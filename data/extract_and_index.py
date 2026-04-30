import sys
import os
import requests
from collections import Counter #Pour avoir la distribution des labels
from pypdf import PdfReader
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from app.models import Documents, Chunk
from app.database import SessionLocal
from app.ml import collection, model
from app.classifier import classifier_chunk

db = SessionLocal()

filepath = os.path.join(os.path.dirname(__file__), 'temp') #os.path.dirname renvoie le dossier du fichier en cours d'exécution. os.path.join permet de lier cette réponse avec "temp" pour construire le chemin vers ce dossier
os.makedirs(filepath, exist_ok=True) #Crée le dossier temp s'il n'existe pas



#Récupérer les documents

for num, doc in enumerate(db.query(Documents).all()):
    print(f"Début de l'itération {num}")
    print(f"Tentative : {doc.ticker}_{doc.type_document}_{doc.annee}.pdf")
    

    if db.query(Chunk).filter(Chunk.document_id == doc.id).first():
        print("Les chunks associés existent déjà")
        continue
    try: #On doit entourer raise_for_status d'un try et except
        response = requests.get(
            f"https://huggingface.co/datasets/V4dl/sbf120-pdfs/resolve/main/{doc.ticker}_{doc.type_document}_{doc.annee}.pdf",
        headers={"User-Agent": "Mozilla/5.0"}
        )
        response.raise_for_status() #Méthode qui signale le statut d'une requête avortée, et ne fait rien si la requête est exécutée correcrement
    except Exception as e:
        print(f'Tentative échouée : {e}')
        continue #S'il y a une erreur; on porsuit avec le document suivant pour éviter de planter plus loin
    
    
    #On récupère le contenu
    content = response.content
    new_filepath = os.path.join(filepath, f'{doc.ticker}_{doc.type_document}_{doc.annee}.pdf')
    with open(new_filepath, "wb") as f: #wb signifie write binary, nécessaire pour un pdf
        f.write(content)

    #On séquence le contenu page par page
    reader = PdfReader(new_filepath)
    list_of_pages = [page.extract_text() for page in reader.pages] #Format liste de cohésion qui évite de faire une boucle
    
    #On génère les chunks à partir du texte extrait dans la list_of_pages, et l'embedding
    for num_page, page in enumerate(list_of_pages): #enumerate permet de récupérer le contenu et l'index de la page (ça évite de rajouter une variable qui prend +1 pour indiquer le numéro de page)
        words = page.split()
        start = 0
        chunks = []
        while start < len(words):
            chunks.append(" ".join(words[start:start+500])) #join sert à concaténer des strings avec le séparateur " ". On évite ainsi de faire une boucle pour sommer tous les strings
            start = start + 500 - 50
        #On insère les chunks créés dans la base Chunks, page par page
        for index, chunk in enumerate(chunks):
            type_de_chunk, scores = classifier_chunk(chunk) #On nomme chaque élément du tuple pour ne pas avoir à utiliser un index
            print(f"Type de chunk : {type_de_chunk} | Scores : {scores}")
            chunk_obj = Chunk(document_id=doc.id, page_number=num_page, chunk_index=index, texte=chunk, chunk_type=type_de_chunk)
            
            db.add(chunk_obj) 
            db.flush() #On l'intègre pour créer l'id des chunks sans commit pour autant. S'il y a un problème, on peut toujours rollback()

            #Embedding
            vect = model.encode(chunk) #Embedding : model.encode prend un string et retourne un vecteur
            #Ajout des chunks à la collection
            collection.add(
                ids=[f"{chunk_obj.id}"],
                embeddings=[vect],
                metadatas=[ #prend une liste de dictionnaire
                    {"document_id": doc.id,
                    "ticker": doc.ticker,
                    "annee": doc.annee,
                    "page_du_chunk": chunk_obj.page_number,
                    "index_du_chunk": chunk_obj.chunk_index,
                    "type_de_chunk": chunk_obj.chunk_type}
                ]
            )
        
        db.commit()
    os.remove(new_filepath)
    print(f"Succès de l'itération {num}")
print(f"Vecteurs dans ChromaDB : {collection.count()}")
chunks = db.query(Chunk).all()
distribution = Counter(c.chunk_type for c in chunks)
print(distribution)
