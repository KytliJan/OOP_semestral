#1#

from sqlalchemy.orm import Mapped, relationship

class StockItem: # Rodičovská třída pro všechny skladované součásti
    #fix pro operations.py - přidání anotace pro správné fungování při přesunu zásob mezi místy
    id: int
    type: str
    balances: Mapped[list["StockBalance"]]


    def __init__(self, name, category,
                 application=None, material=None,
                 diameter=None, length=None):

        self.name = name
        self.category = category        # Kategorie součástí (např. šroub, matice, podložka, polotovar, náhradní díl)
        self.application = application
        self.material = material
        self.diameter = diameter
        self.length = length

    def display_info(self):
        print(f"Název: {self.name}")
        print(f"Kategorie: {self.category}")
        print(f"Použití: {self.application}")
        print(f"Materiál: {self.material}")
        print(f"Průměr: {self.diameter} mm")
        print(f"Délka: {self.length} mm")


class Fastener(StockItem): # Třída pro reprezentaci spojovacích prvků

    def __init__(self, name, category, diameter,
                 length, material, application=None):

        super().__init__(name, category, application, material, diameter, length)


class Bolt(Fastener):
    def __init__(self, name, diameter, length, material,
                 head_type=None, drive_type=None, application=None):

        super().__init__(
            name=name,
            category="Šroub",
            diameter=diameter,
            length=length,
            material=material,
            application=application
        )

        self.head_type = head_type      #šestihranná, válcová, zápustná…
        self.drive_type = drive_type    #křížová, plochá, imbusová, torx…

    def display_info(self):
        super().display_info()
        print(f"Typ hlavy: {self.head_type}")
        print(f"Typ drážky: {self.drive_type}")


class Nut(Fastener):
    def __init__(self, name, diameter, material, head_shape=None, 
                 application=None):

        super().__init__(
            name=name,
            category="Matice",
            diameter=diameter,
            length=None,
            material=material,
            application=application
        )

        self.head_shape = head_shape      #šestihranná, čtyřhranná, uzavřená…

    def display_info(self):
        super().display_info()
        print(f"Tvar hlavy: {self.head_shape}")


class Washer(Fastener):
    def __init__(self, name, diameter, material, 
                 washer_type=None, application=None):

        super().__init__(
            name=name,
            category="Podložka",
            diameter=diameter,
            length=None,
            material=material,
            application=application
        )

        self.washer_type = washer_type      #plochá, pružná, zajišťovací…

    def display_info(self):
        super().display_info()
        print(f"Typ podložky: {self.washer_type}")


#class Screw, O-ring, Rivet, Pin, Clip...


class Item(StockItem): # Třída pro reprezentaci ostatních součástí

    def __init__(self, name, category, application, material=None, diameter=None, length=None):
        
        super().__init__(name, category, application, material, diameter, length)


class Stock(Item): # Třída pro reprezentaci polotovarů a materiálů

    def __init__(self, name,  material, diameter=None,
                  length=None, width=None, height=None, thickness=None):
        
        super().__init__(
            name=name, 
            category="Polotovar", 
            application=None, 
            material=material, 
            diameter=diameter, 
            length=length
            )

        self.width = width
        self.height = height
        self.thickness = thickness

    def display_info(self):
        super().display_info()
        print(f"Šířka: {self.width} mm")
        print(f"Výška: {self.height} mm")
        print(f"Tloušťka: {self.thickness} mm")

        
#class Drillbit, Abrasive, Machining...


class StorageLocation: # Sjednocená třída pro skladovací místa
    #fix pro operations.py - přidání anotací pro správné fungování při přesunu zásob mezi místy
    id: int
    position: str
    description: str
    x_coordinate: float | None
    y_coordinate: float | None

    def __init__(self, position, description,
                 x_coordinate=None, y_coordinate=None):

        self.position = position
        self.description = description
        self.x_coordinate = x_coordinate
        self.y_coordinate = y_coordinate

    def __str__(self):  

            return (
                f"Kde: {self.position}, "
                f"{self.description}, "
                f"X: {self.x_coordinate}, "
                f"Y: {self.y_coordinate}"
            )


class StockBalance: #Evidence množství položky na konkrétním skladovacím místě - 1 položka může být na více místech

    #fix pro operations.py - přidání anotací pro správné fungování při přesunu zásob mezi místy
    id: int
    stock_item_id: int | None
    location_id: int | None
    quantity: int
    item: Mapped["StockItem | None"]
    location: Mapped["StorageLocation | None"]

    def __init__( self, item=None, location=None, quantity=1, 
                 stock_item_id=None, location_id=None):
        
        self.item = item
        self.location = location
        self.quantity = quantity
        self.stock_item_id = stock_item_id #id položky v databázi 
        self.location_id = location_id


class Inventory: # Třída pro správu inventáře a skladovacích míst

    def __init__(self):

        self.fasteners = []
        self.items = []
        self.locations = []


    # Pridani/ odstraneni skladovaciho mista
    def add_location(self, location):

        if location in self.locations:
            print("Skladovaci misto uz existuje.")
            return
    
        self.locations.append(location)

    def remove_location(self, location):


        if location not in self.locations:
            print("Skladovaci misto nebylo nalezeno.")
            return

        for fastener in self.fasteners:
            if fastener.location is location:
                print("Misto je stale pouzivano.")
                return

        for item in self.items:
            if item.location is location:
                print("Misto je stale pouzivano.")
                return

        if location in self.locations:
            self.locations.remove(location)


    # Pridani/ odstraneni soucasti
    def add_fastener(self, fastener, location):

        if location not in self.locations:
            print("Chyba: Skladovaci misto neexistuje.")
            return

        fastener.location = location
        self.fasteners.append(fastener)

    def remove_fastener(self, fastener):

        if fastener in self.fasteners:
            self.fasteners.remove(fastener) 
        else:
            print("Chyba: Položka nebyla nalezena v inventáři.")

    def add_item(self, item, location):

        if location not in self.locations:
            print("Chyba: Skladovaci misto neexistuje.")
            return

        item.location = location
        self.items.append(item)

    def remove_item(self, item):
        if item in self.items:
            self.items.remove(item)
        else:
            print("Chyba: Položka nebyla nalezena v inventáři.")


    # Presun soucasti
    def move_fastener(self, fastener, new_location):

        if fastener not in self.fasteners:
            print("Soucast neni evidovana ve skladu.")
            return

        if new_location not in self.locations:
            print("Nove skladovaci misto neexistuje.")
            return

        fastener.location = new_location

    def move_item(self, item, new_location):

        if item not in self.items:
            print("Položka neni evidovana ve skladu.")
            return

        if new_location not in self.locations:
            print("Nove skladovaci misto neexistuje.")
            return

        item.location = new_location



    # Vyhledávání podle názvu
    def search_by_name(self, items, name):
        """Vyhledá položky podle části názvu."""
        if not name:
            return items

        return [
            item for item in items
            if name.lower() in item["name"].lower()
        ]

    # Filtrování podle průměru
    def search_by_diameter(self, items, diameter):
        """Vyhledá položky podle průměru."""
        if diameter is None or diameter == "":
            return items

        diameter = float(diameter)

        return [
            item for item in items
            if item["diameter"] is not None
            and float(item["diameter"]) == diameter
        ]

    # Kombinované filtrování
    def search(
        self,
        items,
        name=None,
        category=None,
        material=None,
        diameter=None,
        position=None
    ):
        """Filtruje skladové položky podle zadaných parametrů."""

        results = items

        # Filtrování podle názvu
        if name:
            results = [
                item for item in results
                if name.lower() in item["name"].lower()
            ]

        # Filtrování podle kategorie
        if category:
            results = [
                item for item in results
                if item["category"] == category
            ]

        # Filtrování podle materiálu
        if material:
            results = [
                item for item in results
                if item["material"]
                and item["material"].lower() == material.lower()
            ]

        # Filtrování podle průměru
        if diameter is not None and diameter != "":
            diameter = float(diameter)

            results = [
                item for item in results
                if item["diameter"] is not None
                and float(item["diameter"]) == diameter
            ]

        # Filtrování podle regálu
        if position:
            results = [
                item for item in results
                if any(
                    balance["position"] == position
                    for balance in item["balances"]
                )
            ]

        return results

    # Kombinovane filtrovani
    #def search(self, name=None, diameter=None,
    #           length=None, material=None):
#
    #    results = []
#
    #    for item in self.fasteners:
#
    #        if name is not None:
    #            if name.lower() not in item.name.lower():
    #                continue
#
    #        if diameter is not None:
    #            if item.diameter != diameter:
    #                continue
#
    #        if length is not None:
    #            if item.length != length:
    #                continue
#
    #        if material is not None:
    #            if item.material.lower() != material.lower():
    #                continue
#
    #        results.append(item)
#
    #    return results


    # Vypis celeho skladu
    def display_inventory(self):

        print("SPOJOVACÍ MATERIÁL")

        for fastener in self.fasteners:
            print("----------------------")
            fastener.display_info()
            print(f"Umístění: {fastener.location}")

        print("\nOSTATNÍ SOUČÁSTI")

        for item in self.items:
            print("----------------------")
            item.display_info()
            print(f"Umístění: {item.location}")



####TESTOVANI####

## Vytvoreni skladu
#inventory = Inventory()
#
## Skladovaci mista
#prosrouby = StorageLocation("Garáž", "Regál A", 10, 5)
#prodily = StorageLocation("Koňská", "Regal B, police 1")
#
#inventory.add_location(prosrouby)
#inventory.add_location(prodily)
#
## Spojovaci material
#m8_40_88 = Bolt(name="Šroub M8x40", diameter=8, length=40,
#                    material="Ocel 8.8", quantity=150,head_type="šestihranná")
#m15_55_109 = Bolt(name="Šroub M15x55", diameter=15, length=55,
#                      material="Ocel 10.9", quantity=30, application="Traktor 120248",drive_type="Plochá drážka")
#
## Ostatni soucast
#carburetor = Item(name="Karburátor", category="Náhradní díly", application="Motocykl Jawa 350")
#carburetor_zetor = Item(name="Karburátor Zetor", category="Náhradní díly", application="Traktor Zetor 120248", quantity=2)
#d20_50_steel = Stock(name="Kulatina D20x50", material="Ocel", quantity=5, diameter=20, length=50)
#l20_30_800 = Stock(name="L profil 20x30x800", material="Hliník", quantity=3, length=800, width=20, height=30)
#
## Pridani do skladu
#inventory.add_fastener(m8_40_88, prosrouby)
#inventory.add_fastener(m15_55_109, prosrouby)
#inventory.add_item(carburetor, prodily)
#inventory.add_item(carburetor_zetor, prodily)
#inventory.add_item(d20_50_steel, prodily)
#inventory.add_item(l20_30_800, prodily)
#
## Test
#m8_40_88.display_info()
#print(m8_40_88.location)        
#print("-----------------------")
#m15_55_109.display_info()
#print(m15_55_109.location.position)
#print("-----------------------")
#carburetor.display_info()
#print(carburetor.location)
#print("-----------------------")
#carburetor_zetor.display_info()
#print(carburetor_zetor.location.position)
#print("-----------------------")
#inventory.display_inventory()
#
#print("-----------------------")
#print("-----------------------")
#
#inventory.move_item(carburetor, prosrouby)
#inventory.remove_fastener(m15_55_109)
#m8_40_88.remove_stock(20)
#carburetor_zetor.add_stock(3)
#inventory.display_inventory()