from fastapi import APIRouter, Depends, Query
from app.database import get_db
from app.models import Documents, Chunk
from fastapi.exceptions import HTTPException
from app.schemas import DocumentRead, ChunkResult
from app.ml import collection, model


router = APIRouter()

@router.get("/search", response_model=list[ChunkResult]) #On applique le modèle de réponse qu'on a créé dans schemas.py / list() permet d'avoir plusieurs entrées simultanément
def get_chunks(q: str, n: int=10, type_de_chunk: list[str]=Query(default=["financier", "narratif"]), db=Depends(get_db)): #Appeler Query ici permet de signaler à fastapi que l'url doit accepter plusieurs types de chunk, et que s'il n'y en a pas, il doit prendre les 2 par défaut
    vect = model.encode(q)
    response = collection.query(query_embeddings=[vect], n_results=n)

    query = db.query(Chunk)
    query = query.filter(Chunk.id.in_([int(id) for id in response["ids"][0]])) #[0] parce que chromadb retourne une liste de listes (une par requête)
    query = query.filter(Chunk.chunk_type.in_(type_de_chunk))

    chunks = query.all() #On reprend tous les chunks filtrés juste avant
    resultats = []
    for chunk in chunks:
        i = response["ids"][0].index(str(chunk.id)) #On récupère l'index de chunk à chaque itération
        dist = response["distances"][0][i] #dans l'élément "distances" de la réponse, à l'emplacement i de la liste
        resultats.append(ChunkResult( #On applique la méthode ChunkResult comme définie dans schemas.py pour renvoyer un formalisme adaptés des résultats
            texte = chunk.texte,
            ticker = response["metadatas"][0][i]["ticker"], #Les metadatas sont un dictionnaire par chunk filtré. On va y chercher le ticker de i
            annee = response["metadatas"][0][i]["annee"],
            numero_de_page = chunk.page_number,
            score_similarite = response["distances"][0][i],
            chunk_type = chunk.chunk_type
        ))
    return resultats
