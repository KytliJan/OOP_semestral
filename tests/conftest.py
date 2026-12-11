# Příprava testovací databáze a prostředí



import os

# Nastavení testovací databáze ještě před importem aplikace
os.environ["OOP_DATABASE_URL"] = "sqlite://"

import pytest

from database import Base, engine, SessionLocal
from classes import StorageLocation

# Import aplikace zajistí registraci všech mapovaných tříd
import app as app_module


@pytest.fixture(autouse=True)
def reset_database():
    """Před každým testem vytvoří prázdnou databázi."""

    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)

    yield

    Base.metadata.drop_all(bind=engine)


@pytest.fixture
def locations():
    """Vytvoří tři testovací skladovací místa."""

    with SessionLocal() as session:

        location_a = StorageLocation(
            "Regál A", "Pozice A1", 1, 1
        )

        location_b = StorageLocation(
            "Regál A", "Pozice A2", 1, 2
        )

        location_c = StorageLocation(
            "Regál B", "Pozice B1", 1, 1
        )

        session.add_all([
            location_a,
            location_b,
            location_c
        ])

        session.commit()

        return {
            "A": location_a.id,
            "B": location_b.id,
            "C": location_c.id
        }


@pytest.fixture
def client():
    """Vytvoří testovacího klienta Flask aplikace."""

    app_module.app.config.update(TESTING=True)

    with app_module.app.test_client() as client:
        yield client
