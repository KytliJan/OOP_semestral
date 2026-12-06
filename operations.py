# Zajišťuje komunikaci mezi webovou aplikací a databází – přidávání položek, správa množství, přesun zásob,načítání dat

from sqlalchemy import select
from sqlalchemy.orm import selectinload
from database import SessionLocal
from models import StorageLocation, StockItem, StockBalance, LocationsTable


# =====================================
# SPRÁVA SKLADOVACÍCH MÍST
# =====================================


def add_location(position, description=None,
                 x_coordinate=None, y_coordinate=None):
  
    with SessionLocal() as session:

        existing_location = session.scalar( # Kontrola, zda už místo se stejnou pozicí neexistuje
            select(StorageLocation).where(
                LocationsTable.c.position == position
            )
        )
        if existing_location:
            print("Chyba: Skladovací místo již existuje.")
            return None

        location = StorageLocation(
            position=position,
            description=description,
            x_coordinate=x_coordinate,
            y_coordinate=y_coordinate
        )

        session.add(location)
        session.commit()

        return location.id


def get_locations(): #Vrátí seznam všech skladovacích míst

    with SessionLocal() as session:

        locations = session.scalars(
            select(StorageLocation).order_by(LocationsTable.c.position)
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

def add_stock_item(item, location_id, quantity):

    if not isinstance(quantity,int) or quantity <= 0:
        raise ValueError("Množství musí být kladné.")

    with SessionLocal() as session:

        location = session.get(StorageLocation, location_id)

        if location is None:
            raise ValueError("Skladovací místo nebylo nalezeno.")

        session.add(item) # Přidání položky do databáze

        session.flush() # Zápis položky, abychom získali její ID

        balance = StockBalance( # Vytvoření záznamu o množství na daném místě
            item=item,
            location=location,
            quantity=quantity
        )

        session.add(balance)
        session.commit()

        return item.id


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
                                  if balance.location is not None
                                    else None,
                    "description": balance.location.description
                                    if balance.location is not None
                                    else None,
                    "quantity": balance.quantity
                })

            results.append(item_data)

        return results

def remove_stock_from_location(item_id, location_id, quantity):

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


def move_stock(item_id, source_location_id,
               destination_location_id, quantity):

    if not isinstance(quantity, int):
        raise TypeError("Množství musí být číslo.")
    if quantity <= 0:
        raise ValueError("Množství musí být kladné.")

    if source_location_id == destination_location_id:
        raise ValueError("Zdrojové a cílové místo musí být rozdílné.")

    with SessionLocal() as session:

        # Vyhledání zásoby na zdrojovém místě
        source_balance = session.scalar(
            select(StockBalance).where(
                StockBalance.stock_item_id == item_id,
                StockBalance.location_id == source_location_id
            )
        )

        if source_balance is None:
            raise ValueError("Položka se na zdrojovém místě nenachází.")

        if source_balance.quantity < quantity:
            raise ValueError("Nedostatečné množství na zdrojovém místě.")

        # Vyhledání zásoby na cílovém místě
        destination_location = session.get(
            StorageLocation, destination_location_id
        )

        if destination_location is None:
            raise ValueError("Cílové skladovací místo nebylo nalezeno.")
        
        destination_balance = session.scalar(
            select(StockBalance).where(
                StockBalance.stock_item_id == item_id,
                StockBalance.location_id == destination_location_id
            )
        )

        source_balance.quantity -= quantity

        if source_balance.quantity == 0:
            session.delete(source_balance)
        if destination_balance:
            destination_balance.quantity += quantity

        else:
            destination_balance = StockBalance(
                item=source_balance.item,
                location=destination_location,
                quantity=quantity
            )

            session.add(destination_balance)

        session.commit()
        return True
