
from flask import Flask, render_template, request, redirect, url_for

from database import create_database
from operations import get_stock_items, get_locations, add_location, add_stock_items
from models import Bolt, Nut, Washer, Stock


app = Flask(__name__)

# Vytvoření databáze, pokud ještě neexistuje
create_database()


@app.route("/")
def index():

    items = get_stock_items()
    locations = get_locations()

    message = request.args.get("message")
    error = request.args.get("error")

    return render_template(
        "index.html",
        items=items,
        locations=locations,
        message=message,
        error=error,
    )


@app.route("/locations/add", methods=["POST"])
def add_location_route(): # Zpracuje formulář pro vytvoření skladovacího místa

    position = request.form.get("position", "").strip()
    description = request.form.get("description", "").strip()

    # Kontrola povinného názvu skladovacího místa
    if not position:
        return redirect(
            url_for("index", error="Zadejte název skladovacího místa.")
        )

    # Přidání místa pomocí funkce z operations.py
    location_id = add_location(
        position=position,
        description=description or None,
    )

    # Funkce add_location vrací None, pokud místo již existuje
    if location_id is None:
        return redirect(
            url_for("index", error="Skladovací místo již existuje.")
        )

    return redirect(
        url_for("index", message="Skladovací místo bylo úspěšně vytvořeno.")
    )



@app.route("/items/add", methods=["POST"])
def add_item_route():

    # Načtení všech řádků formuláře
    item_types = request.form.getlist("item_type[]")
    names = request.form.getlist("name[]")
    materials = request.form.getlist("material[]")
    diameters = request.form.getlist("diameter[]")
    lengths = request.form.getlist("length[]")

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
        names, materials, diameters, lengths,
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

            if not name or not material:
                raise ValueError(
                    f"Řádek {i + 1}: Název a materiál jsou povinné."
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
