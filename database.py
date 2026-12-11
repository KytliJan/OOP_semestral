import os
from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker
from sqlalchemy.pool import StaticPool


# Umístění databázového souboru
BASE_DIR = Path(__file__).resolve().parent

# Testovací databáze se nastaví přes OOP_DATABASE_URL.
# Pokud proměnná není nastavena, použije se běžná databáze.
DATABASE_URL = os.getenv(
    "OOP_DATABASE_URL",
    f"sqlite:///{BASE_DIR / 'inventory.db'}"
)

# Výchozí nastavení připojení
if DATABASE_URL == "sqlite://":
    engine = create_engine(
        DATABASE_URL,
        echo=True,
        connect_args={"check_same_thread": False},
        poolclass=StaticPool
    )
else:
    engine = create_engine(
        DATABASE_URL,
        echo=True
    )


# Základní třída pro mapované modely
class Base(DeclarativeBase):
    pass


# Vytváření databázových relací
SessionLocal = sessionmaker(
    bind=engine,
    expire_on_commit=False
)


# Vytvoření databázových tabulek
def create_database():
    Base.metadata.create_all(engine)