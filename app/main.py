from fastapi import FastAPI
from app.routers.documents import router as documents_router
from app.routers.search import router as search_router
from app.database import Base, engine

app = FastAPI()

@app.get("/")
async def root():
    return {"message": "Bienvenue sur l'API SBF-120"}

app.include_router(documents_router)#for FastAPI to know all the /documents routes
app.include_router(search_router)#for FastAPI to know all the /search routes

Base.metadata.create_all(bind=engine)#To create all the tables in the SQLite file when the app starts if they don't exist yet