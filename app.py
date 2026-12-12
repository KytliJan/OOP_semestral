
from flask import Flask, render_template, request, redirect, url_for

from database import create_database
from operations import get_stock_items, get_locations, add_stock_items, remove_stock_from_location, move_stock
from models import Bolt, Nut, Washer, Stock, Item
from classes import Inventory

app = Flask(__name__)

# Vytvoření databáze, pokud ještě neexistuje
create_database()


@app.route("/")
def index():

    items = get_stock_items()
    locations = get_locations()
    materials = sorted({
        item["material"] for item in items if item["material"]
    })

    message = request.args.get("message")
    error = request.args.get("error")

    return render_template(
        "index.html",
        items=items,
        locations=locations,
        materials=materials,
        message=message,
        error=error,
    )



@app.route("/locations")
def locations_page():
    """Stránka se seznamem skladovacích míst."""

    locations = get_locations()

    return render_template(
        "locations.html",
        locations=locations
    )


@app.route("/items")
def items_page():
    """Stránka se seznamem a filtrováním skladových položek."""

    # Načtení položek z databáze
    items = get_stock_items()
    locations = get_locations()

    # Vytvoření objektu pro filtrování
    inventory = Inventory()

    # Načtení hodnot z filtračního formuláře
    name = request.args.get("name", "").strip()
    category = request.args.get("category", "").strip()
    material = request.args.get("material", "").strip()
    diameter = request.args.get("diameter", "").strip()
    position = request.args.get("position", "").strip()

    # Prázdné hodnoty převedeme na None
    name = name or None
    category = category or None
    material = material or None
    diameter = diameter or None
    position = position or None

    error = request.args.get("error")
    message = request.args.get("message")

    try:
        # Filtrování položek pomocí třídy Inventory
        filtered_items = inventory.search(
            items=items,
            name=name,
            category=category,
            material=material,
            diameter=diameter,
            position=position
        )

    except ValueError:
        filtered_items = []
        error = "Průměr musí být zadán jako platné číslo."

    # Filtrační hodnoty odvozujeme ze skutečných dat v databázi.
    materials = sorted({
        item["material"] for item in items if item["material"]
    })
    categories = sorted({
        item["category"] for item in items if item["category"]
    })
    positions = sorted({
        location["position"] for location in locations
    })

    return render_template(
        "items.html",
        items=filtered_items,
        locations=locations,
        name=name or "",
        category=category or "",
        material=material or "",
        diameter=diameter or "",
        position=position or "",
        materials=materials,
        categories=categories,
        positions=positions,
        error=error,
        message=message,
        result_count=len(filtered_items)
    )


def get_form_int(field_name):
    """Načte povinnou hodnotu z formuláře a převede ji na celé číslo."""

    value = request.form.get(field_name)

    if value is None or value.strip() == "":
        raise ValueError(f"Pole {field_name} nebylo vyplněno.")

    try:
        return int(value)
    except ValueError:
        raise ValueError(
            f"Pole {field_name} musí obsahovat celé číslo."
        ) from None


@app.route("/items/remove", methods=["POST"])
def remove_item_route():

    try:
        item_id = get_form_int("item_id")
        location_id = get_form_int("location_id")
        quantity = get_form_int("quantity")

        remove_stock_from_location(
            item_id,
            location_id,
            quantity
        )

        message = "Zásoba byla úspěšně odebrána."

        return redirect(url_for("items_page", message=message))

    except (ValueError, TypeError) as error:
        return redirect(url_for("items_page", error=str(error)))


@app.route("/items/move", methods=["POST"])
def move_item_route():

    try:
        item_id = get_form_int("item_id")
        source_location_id = get_form_int("source_location_id")
        destination_location_id = get_form_int("destination_location_id")
        quantity = get_form_int("quantity")

        move_stock(
            item_id,
            source_location_id,
            destination_location_id,
            quantity
        )

        message = "Zásoba byla úspěšně přesunuta."

        return redirect(url_for("items_page", message=message))

    except (ValueError, TypeError) as error:
        return redirect(url_for("items_page", error=str(error)))


@app.route("/items/add", methods=["POST"])
def add_item_route():

    # Načtení všech řádků formuláře
    item_types = request.form.getlist("item_type[]")
    names = request.form.getlist("name[]")
    materials = request.form.getlist("material[]")
    diameters = request.form.getlist("diameter[]")
    lengths = request.form.getlist("length[]")
    categories = request.form.getlist("category[]")
    applications = request.form.getlist("application[]")

    head_types = request.form.getlist("head_type[]")
    drive_types = request.form.getlist("drive_type[]")
    head_shapes = request.form.getlist("head_shape[]")
    washer_types = request.form.getlist("washer_type[]")

    widths = request.form.getlist("width[]")
    heights = request.form.getlist("height[]")
    thicknesses = request.form.getlist("thickness[]")

    quantities = request.form.getlist("quantity[]")
    location_ids = request.form.getlist("location_id[]")

    # Kontrola, zda mají všechna pole stejný počet řádků
    row_count = len(item_types)

    all_fields = [
        names, materials, diameters, lengths, categories, applications,
        head_types, drive_types, head_shapes, washer_types,
        widths, heights, thicknesses,
        quantities, location_ids
    ]

    if row_count == 0 or any(len(field) != row_count for field in all_fields):
        return redirect(url_for(
            "index",
            error="Formulář obsahuje neúplné nebo nesprávně odeslané údaje."
        ))

    # Pomocná funkce pro převod nepovinných číselných hodnot
    def optional_float(value):
        value = value.strip()

        if not value:
            return None

        number = float(value)

        if number <= 0:
            raise ValueError("Rozměry musí být kladné.")

        return number

    items_to_save = []

    try:

        # Postupné zpracování jednotlivých řádků
        for i in range(row_count):

            item_type = item_types[i]
            name = names[i].strip()
            material = materials[i].strip()

            if not name:
                raise ValueError(
                    f"Řádek {i + 1}: Název položky je povinný."
                )

            if not material and item_type != "item":
                raise ValueError(
                    f"Řádek {i + 1}: Materiál je povinný."
                )

            diameter = optional_float(diameters[i])
            length = optional_float(lengths[i])

            quantity = int(quantities[i])
            location_id = int(location_ids[i])

            if quantity <= 0:
                raise ValueError(
                    f"Řádek {i + 1}: Množství musí být kladné."
                )

            # Vytvoření odpovídajícího objektu
            if item_type == "bolt":

                if diameter is None or length is None:
                    raise ValueError(
                        f"Řádek {i + 1}: Šroub musí mít průměr a délku."
                    )

                item = Bolt(
                    name=name,
                    diameter=diameter,
                    length=length,
                    material=material,
                    head_type=head_types[i].strip() or None,
                    drive_type=drive_types[i].strip() or None,
                )

            elif item_type == "nut":

                if diameter is None:
                    raise ValueError(
                        f"Řádek {i + 1}: Matice musí mít průměr."
                    )

                item = Nut(
                    name=name,
                    diameter=diameter,
                    material=material,
                    head_shape=head_shapes[i].strip() or None,
                )

            elif item_type == "washer":

                if diameter is None:
                    raise ValueError(
                        f"Řádek {i + 1}: Podložka musí mít průměr."
                    )

                item = Washer(
                    name=name,
                    diameter=diameter,
                    material=material,
                    washer_type=washer_types[i].strip() or None,
                )
            elif item_type == "item":
            
                category = categories[i].strip()
                application = applications[i].strip()

                if not category:
                    raise ValueError(
                        f"Řádek {i + 1}: Kategorie součástky je povinná."
                    )

                item = Item(
                    name=name,
                    category=category,
                    application=application or None,
                    material=material or None,
                    diameter=diameter,
                    length=length
                )
            elif item_type == "stock":

                item = Stock(
                    name=name,
                    material=material,
                    diameter=diameter,
                    length=length,
                    width=optional_float(widths[i]),
                    height=optional_float(heights[i]),
                    thickness=optional_float(thicknesses[i]),
                )

            else:
                raise ValueError(
                    f"Řádek {i + 1}: Neznámý typ položky."
                )

            items_to_save.append(
                (item, location_id, quantity)
            )

        # Uložení všech položek najednou
        results = add_stock_items(items_to_save)

    except ValueError as error:

        return redirect(url_for(
            "index",
            error=str(error)
        ))

    # Vyhodnocení výsledků
    existing_count = sum(
        1 for item_id, already_exists in results if already_exists
    )

    new_count = len(results) - existing_count

    if existing_count == len(results):
        message = (
            "Všechny zadané položky již existovaly. "
            "Jejich množství bylo navýšeno."
        )

    elif existing_count > 0:
        message = (
            f"Přidáno nových položek: {new_count}. "
            f"U existujících položek bylo navýšeno množství: {existing_count}."
        )

    else:
        message = f"Úspěšně přidáno položek: {new_count}."

    return redirect(url_for("index", message=message))


if __name__ == "__main__":
    app.run(debug=True)
