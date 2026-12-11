# Kompletně vymaže všechna data - inventář i pozice. Pozice poté vytvoří znovu podle storage_config.py

import sys
from pathlib import Path

# Přidání hlavního adresáře projektu do vyhledávací cesty
PROJECT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_DIR))

from database import Base, engine, SessionLocal
from models import StorageLocation
from storage_configuration.storage_config import get_storage_locations


def reset_inventory():

    # Odstranění dosavadních tabulek.
    Base.metadata.drop_all(bind=engine)

    # Vytvoření tabulek podle aktuálního models.py.
    Base.metadata.create_all(bind=engine)

    # Vytvoření nových skladovacích pozic.
    locations = [
        StorageLocation(**location_data)
        for location_data in get_storage_locations()
    ]

    with SessionLocal() as session:
        try:
            session.add_all(locations)
            session.commit()

            print(
                f"Bylo vytvořeno {len(locations)} skladovacích pozic."
            )

        except Exception:
            session.rollback()
            raise


if __name__ == "__main__":

    print("VAROVÁNÍ!")
    print("Budou odstraněny všechny dosavadní tabulky a jejich data.")
    print("Následně budou vytvořeny nové skladovací pozice.")

    confirmation = input('Pro potvrzení napiš "RESET": ')

    if confirmation == "RESET":
        reset_inventory()
        print("Reset databáze byl dokončen.")

    else:
        print("Reset byl zrušen.")
