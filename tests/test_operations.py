
# Testy přidávání, odebírání a přesouvání zásob

import pytest

from classes import Bolt
from operations import (
    add_stock_item,
    add_stock_to_location,
    get_stock_items,
    remove_stock_from_location,
    move_stock
)


def create_bolt(location_id, quantity=10):
    """Pomocná funkce pro vytvoření testovacího šroubu."""

    bolt = Bolt(
        name="Šroub M8x40",
        diameter=8,
        length=40,
        material="Ocel",
        head_type="Šestihranná",
        drive_type="Imbus"
    )

    return add_stock_item(bolt, location_id, quantity)


def test_add_new_item(locations):
    """T01 – Přidání nové položky."""

    create_bolt(locations["A"], 10)

    items = get_stock_items()

    assert len(items) == 1
    assert items[0]["name"] == "Šroub M8x40"
    assert items[0]["balances"][0]["quantity"] == 10


def test_add_duplicate_same_location(locations):
    """T02 – Přidání stejné položky na stejnou pozici."""

    first = create_bolt(locations["A"], 10)
    second = create_bolt(locations["A"], 5)

    items = get_stock_items()

    assert first[0] == second[0]
    assert second[1] is True
    assert len(items) == 1
    assert items[0]["balances"][0]["quantity"] == 15


def test_add_duplicate_different_location(locations):
    """T03 – Přidání stejné položky na jinou pozici."""

    first = create_bolt(locations["A"], 10)
    second = create_bolt(locations["B"], 5)

    items = get_stock_items()

    assert first[0] == second[0]
    assert second[1] is True
    assert len(items) == 1
    assert len(items[0]["balances"]) == 2


def test_add_invalid_quantity(locations):
    """T04 – Kontrola neplatného množství."""

    bolt = Bolt(
        "Šroub M8x40", 8, 40, "Ocel"
    )

    with pytest.raises(ValueError):
        add_stock_item(bolt, locations["A"], 0)

    assert get_stock_items() == []


def test_remove_part_of_stock(locations):
    """T05 – Částečné odebrání zásoby."""

    item_id, _ = create_bolt(locations["A"], 10)

    remove_stock_from_location(
        item_id, locations["A"], 3
    )

    items = get_stock_items()

    assert items[0]["balances"][0]["quantity"] == 7


def test_remove_all_stock(locations):
    """T06 – Odebrání celé zásoby."""

    item_id, _ = create_bolt(locations["A"], 10)

    remove_stock_from_location(
        item_id, locations["A"], 10
    )

    items = get_stock_items()

    assert len(items) == 1
    assert items[0]["balances"] == []


def test_remove_more_than_available(locations):
    """T07 – Pokus o odebrání nedostatečného množství."""

    item_id, _ = create_bolt(locations["A"], 10)

    with pytest.raises(ValueError):
        remove_stock_from_location(
            item_id, locations["A"], 15
        )

    items = get_stock_items()

    assert items[0]["balances"][0]["quantity"] == 10


def test_move_stock_to_empty_location(locations):
    """T08 – Přesunutí části zásoby na volnou pozici."""

    item_id, _ = create_bolt(locations["A"], 10)

    move_stock(
        item_id,
        locations["A"],
        locations["B"],
        4
    )

    items = get_stock_items()
    balances = items[0]["balances"]

    assert len(balances) == 2

    source = next(
        balance for balance in balances
        if balance["location_id"] == locations["A"]
    )

    destination = next(
        balance for balance in balances
        if balance["location_id"] == locations["B"]
    )

    assert source["quantity"] == 6
    assert destination["quantity"] == 4


def test_move_stock_to_occupied_location(locations):
    """T09 – Přesunutí části zásoby na obsazenou pozici."""

    item_id, _ = create_bolt(locations["A"], 10)

    # Stejnou položku přidáme také na cílovou pozici.
    add_stock_to_location(
        item_id, locations["B"], 5
    )

    move_stock(
        item_id,
        locations["A"],
        locations["B"],
        4
    )

    items = get_stock_items()
    balances = items[0]["balances"]

    assert len(balances) == 2

    source = next(
        balance for balance in balances
        if balance["location_id"] == locations["A"]
    )

    destination = next(
        balance for balance in balances
        if balance["location_id"] == locations["B"]
    )

    assert source["quantity"] == 6
    assert destination["quantity"] == 9


def test_move_to_same_location(locations):
    """T10 – Pokus o přesun na stejnou pozici."""

    item_id, _ = create_bolt(locations["A"], 10)

    with pytest.raises(ValueError):
        move_stock(
            item_id,
            locations["A"],
            locations["A"],
            3
        )

    items = get_stock_items()

    assert items[0]["balances"][0]["quantity"] == 10


def test_move_all_stock(locations):
    """T18 – Přesunutí celé zásoby na jinou pozici."""

    item_id, _ = create_bolt(locations["A"], 10)

    move_stock(
        item_id,
        locations["A"],
        locations["B"],
        10
    )

    items = get_stock_items()
    balances = items[0]["balances"]

    assert len(balances) == 1
    assert balances[0]["location_id"] == locations["B"]
    assert balances[0]["quantity"] == 10


def test_move_more_than_available(locations):
    """T19 – Pokus o přesunutí většího množství, než je dostupné."""

    item_id, _ = create_bolt(locations["A"], 10)

    with pytest.raises(ValueError):
        move_stock(
            item_id,
            locations["A"],
            locations["B"],
            15
        )

    items = get_stock_items()
    balances = items[0]["balances"]

    assert len(balances) == 1
    assert balances[0]["location_id"] == locations["A"]
    assert balances[0]["quantity"] == 10


def test_move_zero_quantity(locations):
    """T20 – Pokus o přesunutí nulového množství."""

    item_id, _ = create_bolt(locations["A"], 10)

    with pytest.raises(ValueError):
        move_stock(
            item_id,
            locations["A"],
            locations["B"],
            0
        )

    items = get_stock_items()

    assert items[0]["balances"][0]["quantity"] == 10


def test_move_negative_quantity(locations):
    """T21 – Pokus o přesunutí záporného množství."""

    item_id, _ = create_bolt(locations["A"], 10)

    with pytest.raises(ValueError):
        move_stock(
            item_id,
            locations["A"],
            locations["B"],
            -3
        )

    items = get_stock_items()

    assert items[0]["balances"][0]["quantity"] == 10


def test_move_to_nonexistent_location(locations):
    """T22 – Pokus o přesunutí zásoby na neexistující pozici."""

    item_id, _ = create_bolt(locations["A"], 10)

    with pytest.raises(ValueError):
        move_stock(
            item_id,
            locations["A"],
            -1,
            3
        )

    items = get_stock_items()

    assert items[0]["balances"][0]["quantity"] == 10


def test_move_boolean_quantity(locations):
    """T23 – Pokus o přesunutí množství typu bool."""

    item_id, _ = create_bolt(locations["A"], 10)

    with pytest.raises(ValueError):
        move_stock(
            item_id,
            locations["A"],
            locations["B"],
            True
        )

    items = get_stock_items()

    assert items[0]["balances"][0]["quantity"] == 10



def test_add_stock_to_location_boolean_quantity(locations):
    """Ověření, že bool není přijat jako celé množství."""

    item_id, _ = create_bolt(locations["A"], 10)

    with pytest.raises(ValueError):
        add_stock_to_location(
            item_id,
            locations["B"],
            True
        )

    items = get_stock_items()

    assert len(items) == 1
    assert len(items[0]["balances"]) == 1
    assert items[0]["balances"][0]["location_id"] == locations["A"]
    assert items[0]["balances"][0]["quantity"] == 10
