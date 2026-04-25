from fastapi import APIRouter, Depends
from app.database import get_db
from app.models import Documents
from fastapi.exceptions import HTTPException
from app.schemas import DocumentRead

router = APIRouter()

@router.get("/documents", response_model=list[DocumentRead])
def get_documents(ticker: str | None = None, annee: int | None = None, type_document: str | None = None, db = Depends(get_db)):

    query = db.query(Documents)

    if ticker:
        query = query.filter(Documents.ticker == ticker)
    if annee:
        query = query.filter(Documents.annee == annee)
    if type_document:
        query = query.filter(Documents.type_document == type_document)
    return query.all()

@router.get("/documents/{id}", response_model=list[DocumentRead])
def get_document(id: int, db = Depends(get_db)):
    
    document = db.query(Documents).filter(Documents.id == id).first() #We need first to actually get the result, as query isn just a request otherwise

    if document is None:
        raise HTTPException(404, detail='Document not found')
    else:
        return document