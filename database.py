from pathlib import Path
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker


# Umístění databázového souboru
BASE_DIR = Path(__file__).resolve().parent  # Directory of the current file
DATABASE_URL = f"sqlite:///{BASE_DIR / 'inventory.db'}" # Database connection URL for SQLite database located in the same directory as this script


# Connection to the database
engine = create_engine(DATABASE_URL, echo=True)


# Base class for declarative models
class Base(DeclarativeBase):
    pass


# Session factory for creating new sessions
SessionLocal = sessionmaker(
    bind=engine,
    expire_on_commit=False
)


# Function to create the database tables based on the defined models
def create_database():
    Base.metadata.create_all(engine)

