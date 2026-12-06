
from operations import (
    get_locations,
    get_stock_items,
    add_location,
    add_stock_to_location,
    remove_stock_from_location,
    move_stock,
)


def get_item_by_name(name):
    """Vyhledá položku podle názvu."""
    items = get_stock_items()

    for item in items:
        if item["name"] == name:
            return item

    return None


def get_quantity(item, location_id):
    """Vrátí množství položky na konkrétním místě."""
    for balance in item["balances"]:
        if balance["location_id"] == location_id:
            return balance["quantity"]

    return 0


def main():
    # 1. Načtení skladovacích míst
    locations = get_locations()

    location_a = next(
        (loc for loc in locations if loc["position"] == "Regál A"),
        None,
    )

    location_b = next(
        (loc for loc in locations if loc["position"] == "Regál B"),
        None,
    )

    if location_a is None:
        raise ValueError("Regál A nebyl nalezen.")

    # Vytvoření Regálu B, pokud ještě neexistuje
    if location_b is None:
        location_b_id = add_location(
            position="Regál B",
            description="Druhé skladovací místo",
        )
        print("Vytvořen Regál B.")
    else:
        location_b_id = location_b["id"]

    location_a_id = location_a["id"]

    # 2. Vyhledání šroubu
    item = get_item_by_name("Šroub M8x40")

    if item is None:
        raise ValueError("Šroub M8x40 nebyl nalezen.")

    item_id = item["id"]

    quantity_a = get_quantity(item, location_a_id)
    quantity_b = get_quantity(item, location_b_id)

    print("\nPočáteční stav:")
    print(f"Regál A: {quantity_a} ks")
    print(f"Regál B: {quantity_b} ks")

    # Ochrana před opakovaným provedením testu
    if quantity_a == 150 and quantity_b == 30:
        print("\nTestovací operace už byly provedeny.")
        print("Nebudou se opakovat.")
        return

    if quantity_a != 150 or quantity_b != 0:
        raise ValueError(
            "Neočekávaný počáteční stav zásob. "
            "Test nebyl proveden, aby nedošlo k poškození dat."
        )

    # 3. Přidání 50 kusů
    add_stock_to_location(
        item_id=item_id,
        location_id=location_a_id,
        quantity=50,
    )
    print("\nPřidáno 50 ks do Regálu A.")

    # 4. Odebrání 20 kusů
    remove_stock_from_location(
        item_id=item_id,
        location_id=location_a_id,
        quantity=20,
    )
    print("Odebráno 20 ks z Regálu A.")

    # 5. Přesun 30 kusů do Regálu B
    move_stock(
        item_id=item_id,
        source_location_id=location_a_id,
        destination_location_id=location_b_id,
        quantity=30,
    )
    print("Přesunuto 30 ks z Regálu A do Regálu B.")

    # 6. Kontrola výsledného stavu
    item = get_item_by_name("Šroub M8x40")

    quantity_a = get_quantity(item, location_a_id)
    quantity_b = get_quantity(item, location_b_id)

    print("\nVýsledný stav:")
    print(f"Regál A: {quantity_a} ks")
    print(f"Regál B: {quantity_b} ks")

    assert quantity_a == 150, "Nesprávné množství v Regálu A."
    assert quantity_b == 30, "Nesprávné množství v Regálu B."

    print("\nVšechny testy operací proběhly úspěšně.")


if __name__ == "__main__":
    main()
