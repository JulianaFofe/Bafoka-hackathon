from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.declarative import declarative_base

DB_URL = 'postgresql+psycopg2://juliana:qwerty@localhost:5432/hackathon'

engine = create_engine(DB_URL)

sessionLocal = sessionmaker(bind = engine)
Base = declarative_base() 

def get_db():
    db = sessionLocal()  
    try:
        yield db         
    finally:
        db.close() 