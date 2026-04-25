from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

engine = create_engine("sqlite+pysqlite:///./data/sbf120.db", connect_args={"check_same_thread": False}) #check same thread is True by default, meaning SQLite denies that another thread than the one opening the connection use it

SessionLocal = sessionmaker(autocommit = False, autoflush = False, bind = engine) #sessionmaker creates a new session each time we call Session local

Base = declarative_base() #Metadata system: when a class inherit from the this and declares cols, the table structure is automatically deduced

#We add the db function which will be called by the router to create a session that can then be used
def get_db():
    db = SessionLocal()
    try:
        yield db #Cède la session au router
    finally:
        db.close()