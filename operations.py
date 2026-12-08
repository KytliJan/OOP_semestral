# Zajišťuje komunikaci mezi webovou aplikací a databází – přidávání položek, správa množství, přesun zásob,načítání dat

from sqlalchemy import select, inspect
from sqlalchemy.orm import selectinload
from database import SessionLocal
from models import (StorageLocation, StockItem, StockBalance, LocationsTable, BalancesTable)


# =====================================
# SPRÁVA SKLADOVACÍCH MÍST
# =====================================


def get_locations(): #Vrátí seznam všech skladovacích míst

    with SessionLocal() as session:

        locations = session.scalars(
            select(StorageLocation).order_by(
                LocationsTable.c.position,
                LocationsTable.c.x_coordinate,
                LocationsTable.c.y_coordinate
            )
        ).all()

        return [
            {
                "id": location.id,
                "position": location.position,
                "description": location.description,
                "x_coordinate": location.x_coordinate,
                "y_coordinate": location.y_coordinate
            }
            for location in locations
        ]


# =====================================
# SPRÁVA SKLADOVÝCH POLOŽEK
# =====================================


def _add_stock_item_to_session(session, item, location_id, quantity):
    """Přidá položku do otevřené databázové relace."""

    if not isinstance(quantity, int) or isinstance(quantity, bool) or quantity <= 0:
        raise ValueError("Množství musí být kladné celé číslo.")

    location = session.get(StorageLocation, location_id)

    if location is None:
        raise ValueError("Skladovací místo nebylo nalezeno.")

    mapper = inspect(type(item))

    # Zjištění názvu sloupce používaného pro rozlišení podtříd
    discriminator = mapper.polymorphic_on.key

    comparison_fields = [
        attribute.key
        for attribute in mapper.column_attrs
        if attribute.key not in ("id", discriminator)
    ]

    # Vyhledání existující položky stejného typu
    existing_items = session.scalars(select(StockItem)).all()

    existing_item = None

    for stored_item in existing_items:

        if type(stored_item) is not type(item):
            continue

        if all(
            getattr(stored_item, field, None)
            == getattr(item, field, None)
            for field in comparison_fields
        ):
            existing_item = stored_item
            break

    if existing_item is not None:

        balance = session.scalar(
            select(StockBalance).where(
                StockBalance.stock_item_id == existing_item.id,
                StockBalance.location_id == location_id,
            )
        )

        if balance is not None:
            balance.quantity += quantity

        else:
            new_balance = StockBalance(
                item=existing_item,
                location=location,
                quantity=quantity,
            )
            session.add(new_balance)

        return existing_item.id, True

    # Nová položka
    session.add(item)
    session.flush()

    new_balance = StockBalance(
        item=item,
        location=location,
        quantity=quantity,
    )

    session.add(new_balance)

    return item.id, False


def add_stock_item(item, location_id, quantity):
    """Přidá jednu položku a potvrdí změny."""

    with SessionLocal() as session:

        result = _add_stock_item_to_session(
            session, item, location_id, quantity
        )

        session.commit()

        return result


def add_stock_items(items):
    """Přidá více položek v rámci jedné databázové transakce."""

    with SessionLocal() as session:

        results = []

        for item, location_id, quantity in items:

            result = _add_stock_item_to_session(
                session, item, location_id, quantity
            )

            results.append(result)

        # Potvrzení všech řádků najednou
        session.commit()

        return results


def add_stock_to_location(item_id, location_id, quantity):

    if not isinstance(quantity, int) or quantity <= 0:
        raise ValueError("Množství musí být kladné.")

    with SessionLocal() as session:

        item = session.get(StockItem, item_id)
        location = session.get(StorageLocation, location_id)

        if item is None:
            raise ValueError("Položka nebyla nalezena.")

        if location is None:
            raise ValueError("Skladovací místo nebylo nalezeno.")

        # Vyhledání existující zásoby dané položky na daném místě
        balance = session.scalar(
            select(StockBalance).where(
                StockBalance.stock_item_id == item_id,
                StockBalance.location_id == location_id
            )
        )

        if balance is not None: # Pokud zásoba existuje, navýšíme její množství
            balance.quantity += quantity

        else: # Vytvoříme nový záznam zásoby
           
            balance = StockBalance(
                item=item,
                location=location,
                quantity=quantity
            )

            session.add(balance)

        session.commit()
        return True


def get_stock_items():

    with SessionLocal() as session:

        items = session.scalars(
            select(StockItem).options(
                selectinload(StockItem.balances)
                .selectinload(StockBalance.location
            )
        )
    ).all()

        results = []

        for item in items:

            item_data = {
                "id": item.id,
                "name": item.name,
                "category": item.category,
                "type": item.type,
                "material": item.material,
                "application": item.application,
                "diameter": item.diameter,
                "length": item.length,

                "balances": []
            }

            for balance in item.balances:

                item_data["balances"].append({
                    "location_id": balance.location_id,
                    "position": balance.location.position
                                if balance.location is not None else None,
                    "description": balance.location.description
                                   if balance.location is not None else None,
                    "x_coordinate": balance.location.x_coordinate
                                    if balance.location is not None else None,
                    "y_coordinate": balance.location.y_coordinate
                                    if balance.location is not None else None,
                    "quantity": balance.quantity
                })

            results.append(item_data)

        return results


def remove_stock_from_location(item_id, location_id, quantity):
    """Odebere zadané množství položky z konkrétního místa."""

    if (
        not isinstance(quantity, int)
        or isinstance(quantity, bool)
        or quantity <= 0
    ):
        raise ValueError("Množství musí být kladné celé číslo.")

    with SessionLocal() as session:

        balance = session.scalar(
            select(StockBalance).where(
                StockBalance.stock_item_id == item_id,
                StockBalance.location_id == location_id
            )
        )

        if balance is None:
            raise ValueError("Položka se na tomto místě nenachází.")

        if balance.quantity < quantity:
            raise ValueError("Nedostatečné množství na skladě.")

        balance.quantity -= quantity

        # Pokud zásoba klesne na nulu, odstraníme její záznam
        if balance.quantity == 0:
            session.delete(balance)

        session.commit()

        return True


    if not isinstance(quantity, int):
        raise TypeError("Množství musí být číslo.")

    if quantity <= 0:
        raise ValueError("Množství musí být kladné.")

    with SessionLocal() as session:

        balance = session.scalar(

            select(StockBalance).where(
            StockBalance.stock_item_id == item_id,
            StockBalance.location_id == location_id
        )
        )


        if balance is None:
            raise ValueError("Položka se na tomto místě nenachází.")

        if balance.quantity < quantity:
            raise ValueError("Nedostatečné množství na skladě.")

        balance.quantity -= quantity

        session.commit()


def move_stock(item_id, source_location_id, destination_location_id, quantity):
    """Přesune celou zásobu položky na jiné skladovací místo."""

    if source_location_id == destination_location_id:
        raise ValueError(
            "Zdrojové a cílové místo musí být rozdílné."
        )

    with SessionLocal() as session:

        # Vyhledání zásoby na původním místě
        source_balance = session.scalar(
            select(StockBalance).where(
                StockBalance.stock_item_id == item_id,
                StockBalance.location_id == source_location_id
            )
        )

        if source_balance is None:
            raise ValueError(
                "Položka se na zdrojovém místě nenachází."
            )

        # Uložení údajů před případným odstraněním záznamu
        item = source_balance.item
        quantity = source_balance.quantity

        # Ověření cílového místa
        destination_location = session.get(
            StorageLocation, destination_location_id
        )

        if destination_location is None:
            raise ValueError(
                "Cílové skladovací místo nebylo nalezeno."
            )

        # Vyhledání zásoby na cílovém místě
        destination_balance = session.scalar(
            select(StockBalance).where(
                StockBalance.stock_item_id == item_id,
                StockBalance.location_id == destination_location_id
            )
        )

        # Odebrání celé zásoby z původního místa
        session.delete(source_balance)

        if destination_balance is not None:

            # Pokud zásoba na cílovém místě existuje, navýšíme ji
            destination_balance.quantity += quantity

        else:

            # Jinak vytvoříme nový záznam zásoby
            destination_balance = StockBalance(
                item=item,
                location=destination_location,
                quantity=quantity
            )

            session.add(destination_balance)

        session.commit()

        return True