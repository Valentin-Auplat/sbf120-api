from app.database import SessionLocal
from app.models import Entreprise, Documents

db = SessionLocal()

liste1 = [["MC", "LVMH", "Luxe"], ["BNP", "BLP Paribas", "Finance"], ["AI", "Air Liquide", "Chimie"]]
for list in liste1:
    entreprise = Entreprise(ticker=list[0], nom=list[1], secteur=list[2])
    db.add(entreprise)

liste2 = [["rapport annuel", 2022, 250, "MC"], ["rapport annuel", 2023, 280, "MC"]]
for list in liste2:
    document = Documents(type_document=list[0], annee=list[1], nombre_de_pages=list[2], ticker=list[3])
    db.add(document)

db.commit()
db.close()
