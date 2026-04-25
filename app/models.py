from sqlalchemy import Column, Integer, String, ForeignKey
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

#La table de jonction ci-dessous permet de ne pas démultiplier le nombre de colonnes ou de lignes de la base Entreprises
#On utilise la paire ticker x indice (les 2 ont primary_key=True, et sont considérés comme une paire) pour créer une nouvelle base qui prend en charge cette feature
class EntrepriseIndice(Base):
    __tablename__ = "indices_entreprises"

    ticker = Column(String, ForeignKey("entreprises.ticker"), primary_key=True)
    indice = Column(String, primary_key=True)
