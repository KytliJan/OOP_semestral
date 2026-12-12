# Aktualizace skladovacích pozic v databázi podle storage_config.py, aniž by došlo k odstranění zásob.

import sys
from pathlib import Path

# Přidání hlavního adresáře projektu do vyhledávací cesty
PROJECT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_DIR))

from sqlalchemy import select

from database import SessionLocal
from models import StorageLocation, BalancesTable
from storage_configuration.storage_config import get_storage_locations

def update_storage_locations():
    """Aktualizuje skladovací pozice bez mazání inventáře."""

    # Načtení požadovaných pozic z konfigurace
    new_locations = get_storage_locations()

    # Jednoznačný klíč každé pozice
    desired_keys = {
        (
            location["position"],
            location["x_coordinate"],
            location["y_coordinate"]
        )
        for location in new_locations
    }

    added = 0
    removed = 0
    preserved = 0

    with SessionLocal() as session:
        try:
            # Načtení všech současných skladovacích pozic
            existing_locations = session.scalars(
                select(StorageLocation)
            ).all()

            existing_keys = set()

            for location in existing_locations:

                key = (
                    location.position,
                    location.x_coordinate,
                    location.y_coordinate
                )

                existing_keys.add(key)

                # Aktualizace již existující pozice
                if key in desired_keys:
                    matching_data = next(
                        data for data in new_locations
                        if (
                            data["position"],
                            data["x_coordinate"],
                            data["y_coordinate"]
                        ) == key
                    )

                    location.description = matching_data["description"]

                else:
                    # Kontrola, zda se na pozici nachází nějaká zásoba
                    balance = session.execute(
                        select(BalancesTable.c.id)
                        .where(
                            BalancesTable.c.location_id == location.id
                        )
                        .limit(1)
                    ).first()

                    if balance is not None:
                        # Obsazenou pozici nesmažeme
                        preserved += 1
                        print(
                            f"Pozice {location.position} "
                            f"({location.x_coordinate}, "
                            f"{location.y_coordinate}) nebyla odstraněna, "
                            "protože obsahuje skladovou zásobu."
                        )

                    else:
                        # Prázdnou nepotřebnou pozici odstraníme
                        session.delete(location)
                        removed += 1

            # Vytvoření nových pozic, které v databázi chybí
            for location_data in new_locations:

                key = (
                    location_data["position"],
                    location_data["x_coordinate"],
                    location_data["y_coordinate"]
                )

                if key not in existing_keys:
                    session.add(StorageLocation(**location_data))
                    added += 1

            session.commit()

            print("Aktualizace skladovacích pozic byla dokončena.")
            print(f"Přidáno pozic: {added}")
            print(f"Odstraněno pozic: {removed}")
            print(f"Zachováno obsazených pozic: {preserved}")

        except Exception:
            session.rollback()
            raise


if __name__ == "__main__":
    update_storage_locations()
