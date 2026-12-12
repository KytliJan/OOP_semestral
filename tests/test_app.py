# Testy Flask rout a webových stránek

from classes import Bolt
from operations import add_stock_item


def test_index_page(client):
    """Ověření hlavní stránky."""

    response = client.get("/")

    assert response.status_code == 200


def test_items_page(client):
    """Ověření stránky skladových položek."""

    response = client.get("/items")

    assert response.status_code == 200


def test_locations_page(client):
    """Ověření stránky skladovacích míst."""

    response = client.get("/locations")

    assert response.status_code == 200


def test_filter_by_name(client, locations):
    """Ověření filtrování skladových položek podle názvu."""

    # Přidání dvou testovacích položek
    bolt1 = Bolt(
        name="Šroub M8x40",
        diameter=8,
        length=40,
        material="Ocel"
    )

    bolt2 = Bolt(
        name="Šroub M10x50",
        diameter=10,
        length=50,
        material="Nerez"
    )

    add_stock_item(bolt1, locations["A"], 10)
    add_stock_item(bolt2, locations["B"], 5)

    # Vyhledání položek obsahujících text M8
    response = client.get("/items?name=M8")

    html = response.get_data(as_text=True)

    assert response.status_code == 200

    # Ověření, že se zobrazila správná položka
    assert "Šroub M8x40" in html

    # Ověření, že se nezobrazila druhá položka
    assert "Šroub M10x50" not in html


def test_filter_invalid_diameter(client):
    """Ověření chybného zadání průměru."""

    response = client.get("/items?diameter=abc")

    assert response.status_code == 200
    assert "Průměr musí být zadán".encode() in response.data


def test_remove_route_invalid_data(client):
    """Ověření odebrání s neplatnými údaji."""

    response = client.post(
        "/items/remove",
        data={
            "item_id": "abc",
            "location_id": "1",
            "quantity": "2"
        }
    )

    assert response.status_code == 302
    assert "error=" in response.headers["Location"]


def test_move_route_invalid_data(client):
    """Ověření přesunu s neplatnými údaji."""

    response = client.post(
        "/items/move",
        data={
            "item_id": "abc",
            "source_location_id": "1",
            "destination_location_id": "2"
        }
    )

    assert response.status_code == 302
    assert "error=" in response.headers["Location"]

def test_material_and_filter_options_are_dynamic(client, locations):
    """Ověření, že materiály, kategorie a regály vycházejí z databáze."""

    bolt = Bolt(
        name="Šroub Ti M8",
        diameter=8,
        length=40,
        material="Titan"
    )

    add_stock_item(bolt, locations["A"], 4)

    index_response = client.get("/")
    items_response = client.get("/items")

    assert index_response.status_code == 200
    assert items_response.status_code == 200

    # Nový materiál se nabídne ve formuláři a také ve filtru.
    assert "Titan" in index_response.get_data(as_text=True)
    assert "Titan" in items_response.get_data(as_text=True)

    # Kategorie a skladovací místa se zobrazují podle skutečných dat.
    items_html = items_response.get_data(as_text=True)
    assert "Šroub" in items_html
    assert "Regál A" in items_html
    assert "Regál B" in items_html
