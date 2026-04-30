from sqlalchemy import Column, Integer, String, ForeignKey, Text
from sqlalchemy.orm import relationship
from app.database import Base

class Entreprise(Base):
    __tablename__ = "entreprises"

    ticker = Column(String, primary_key=True)
    nom = Column(String, nullable=False)
    secteur = Column(String, nullable=True)
    site_source = Column(String, nullable=True)

class Documents(Base):
    __tablename__ = "documents"

    id = Column(Integer, primary_key=True)
    type_document = Column(String, nullable=False)
    annee = Column(Integer, nullable=False)
    nombre_de_pages = Column(Integer, nullable=True)
    ticker = Column(ForeignKey("entreprises.ticker"))
    url_source = Column(String, nullable=True)
    chunks = relationship("Chunk", back_populates="document")


#La table de jonction ci-dessous permet de ne pas démultiplier le nombre de colonnes ou de lignes de la base Entreprises
#On utilise la paire ticker x indice (les 2 ont primary_key=True, et sont considérés comme une paire) pour créer une nouvelle base qui prend en charge cette feature
class EntrepriseIndice(Base):
    __tablename__ = "indices_entreprises"

    ticker = Column(String, ForeignKey("entreprises.ticker"), primary_key=True)
    indice = Column(String, primary_key=True)

class Chunk(Base):
    __tablename__ = "chunks"

    id = Column(Integer, primary_key=True)
    document_id = Column(Integer, ForeignKey("documents.id"), nullable=False)
    page_number = Column(Integer, nullable=False)
    chunk_index = Column(Integer, nullable=False)
    texte = Column(Text, nullable=False)
    tokens_count = Column(Integer, nullable=True)
    chunk_type = Column(String, nullable=True)

    document = relationship("Documents", back_populates="chunks") #Juste du python (pas du SQL) : permet de trouver rapidement le ticker d'un chunk en faisant cette liaison au lieu de devoir faire une requête complète pour trouver des infos sur le document d'où le chunk provient.

