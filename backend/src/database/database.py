from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker
import os
from variables import EnvVars
from dotenv import load_dotenv

load_dotenv()

database_url = os.getenv(EnvVars.DatabaseUrl) 
engine = create_engine(
    url=database_url,
    connect_args= { "check_same_thread": False } if database_url.startswith("sqlite") else {}
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

class Base(DeclarativeBase):
    pass

def get_db():
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()