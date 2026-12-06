# Program pro správu skladových zásob.

from database import create_database
from models import Bolt
from operations import (add_location, get_locations, add_stock_item, get_stock_items
)


def initialize_test_data():
    """Vytvoří ukázková data, pokud ještě v databázi nejsou."""

    # Načtení existujících skladovacích míst
    locations = get_locations()

    # Pokud zatím žádné místo neexistuje, vytvoří se Regál A
    if not locations:
        location_id = add_location(
            position="Regál A",
            description="Hlavní skladovací místo",
        )
        print("Bylo vytvořeno skladovací místo Regál A.")

    else:
        # Použije se první dostupné skladovací místo
        location_id = locations[0]["id"]

    # Načtení existujících položek
    items = get_stock_items()

    # Kontrola, zda už v databázi existuje ukázkový šroub
    bolt_exists = any(
        item["name"] == "Šroub M8x40"
        for item in items
    )

    if not bolt_exists:
        # Vytvoření objektu šroubu
        bolt = Bolt(
            name="Šroub M8x40",
            diameter=8,
            length=40,
            material="Ocel 8.8",
            head_type="Šestihranná",
            drive_type="Vnější šestihran",
        )

        # Uložení položky a jejího množství do databáze
        add_stock_item(
            item=bolt,
            location_id=location_id,
            quantity=150,
        )

        print("Byla vytvořena položka Šroub M8x40.")

    else:
        print("Ukázková položka už v databázi existuje.")


def display_inventory():
    """Vypíše skladovací místa a evidované položky."""

    locations = get_locations()
    items = get_stock_items()

    print("\n========== SKLADOVACÍ MÍSTA ==========")

    for location in locations:
        print(
            f"{location['position']} – "
            f"{location['description'] or 'Bez popisu'}"
        )

    print("\n========== SKLADOVÉ POLOŽKY ==========")

    if not items:
        print("V databázi nejsou žádné položky.")
        return

    for item in items:
        print(f"\nNázev: {item['name']}")
        print(f"Kategorie: {item['category']}")
        print(f"Materiál: {item['material']}")
        print(f"Průměr: {item['diameter']}")
        print(f"Délka: {item['length']}")

        print("Umístění:")

        if not item["balances"]:
            print("  Položka nemá evidované umístění.")

        for balance in item["balances"]:
            print(
                f"  {balance['position']}: "
                f"{balance['quantity']} ks"
            )


def main():
    # Vytvoření databázových tabulek, pokud ještě neexistují
    create_database()

    # Příprava ukázkových dat
    initialize_test_data()

    # Výpis aktuálního obsahu databáze
    display_inventory()


if __name__ == "__main__":
    main()
