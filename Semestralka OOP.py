# semestralka OOP
#Vytvoření knihovny spojovacích prvků pro jednoduché vyhledávání ve skladišti.
# Program s webovým rozhraním s možností vyhledávání součástí za pomoci filtrů.
# Dva možné režimy: uživatel, který může pouze vyhledávat a odebírat/přidávat počet součástek,
# a admin, který může přidávat skladovací místa, měnit pozici součástí, přidávat součásti a upravovat jejich atributy: délku, použití, jméno..


#Postup: 
#1# Základní OOP model
#Vytvořit třídy Fastener, StorageLocation a Inventory. Vyzkoušet vytváření objektů, ukládání do seznamů a vyhledávání.
#2#Databáze
#Přidat SQLite a SQLAlchemy. Naučit se ukládat objekty, načítat je a upravovat jejich atributy.
#3#Vyhledávání a filtry
#Vytvořit metody pro kombinované filtrování podle typu, průměru, délky, materiálu a umístění.
#4#Webové rozhraní
#Pomocí Flask vytvořit stránky, formuláře a přehled skladových položek.
#5#Uživatelské účty a oprávnění
#Přidat přihlašování, rozlišení rolí USER a ADMIN a zabezpečení administrátorských operací.
#6#Dokončení
#Otestovat aplikaci, přidat kontrolu vstupních údajů a případně export skladových dat do CSV nebo Excelu.

#1#

from os import name


class Fastener: # Třída pro reprezentaci spojovacích prvků

    def __init__(self, name, fastener_type, diameter,
                 length, material, quantity, application, location=None):

        self.name = name
        self.fastener_type = fastener_type
        self.diameter = diameter
        self.length = length
        self.material = material
        self.quantity = quantity
        self.application = application
        self.location = location

    def add_stock(self, amount):
        if amount <= 0:
            print("Chyba: Množství musí být kladné.")
            return

        self.quantity += amount

    def remove_stock(self, amount):
        if amount <= 0:
            print("Chyba: Množství musí být kladné.")
            return

        if amount > self.quantity:
            print("Chyba: Nedostatečné skladové množství.")
            return

        self.quantity -= amount

    def display_info(self):
        print(f"Název: {self.name}")
        print(f"Typ: {self.fastener_type}")
        print(f"Průměr: {self.diameter} mm")
        print(f"Délka: {self.length} mm")
        print(f"Materiál: {self.material}")
        print(f"Množství: {self.quantity} ks")
        print(f"Použití: {self.application}")

M8_40_88 = Fastener( "Šroub M8x40", "Šroub", 8, 40, "Ocel 8.8", 150, "Na traktor 120248")
M8_40_88.display_info()


class FastenerLocation: # Třída pro reprezentaci skladovacího místa pro spojovací prvky

    def __init__(self, location, x_coordinate, y_coordinate):

        self.location = location
        self.x_coordinate = x_coordinate
        self.y_coordinate = y_coordinate

    def display_info(self):
        print(f"Umístění: {self.location}")
        print(f"Umístění v X: {self.x_coordinate}")
        print(f"Umístění v Y: {self.y_coordinate}")


location_1 = FastenerLocation(location="Stodola 1", x_coordinate=10, y_coordinate=5)
location_1.display_info()


class Item: # Třída pro reprezentaci ostatních součástí

    def __init__(self, name, application):
        self.name = name
        self.application = application
        self.location = None

    def add_item(self, item):
        self.items.append(item)

    def remove_item(self, item):
        if item in self.items:
            self.items.remove(item)
        else:
            print("Chyba: Součást nebyla nalezena.")

    def display_info(self):
        print(f"Název: {self.name}")
        print(f"Použití: {self.application}")

carburetor = Item(name="Karburátor", application="Motocykl Jawa 350")
<<<<<<< Updated upstream
carburetor.display_inventory()
=======
carburetor.display_info()
>>>>>>> Stashed changes

class ItemLocation: # Třída pro reprezentaci skladovacího místa pro ostatní součásti

    def __init__(self, location, description):

        self.location = location
        self.description = description

    def display_info(self):
        print(f"Umístění: {self.location}")
        print(f"Popis: {self.description}")

location_1 = ItemLocation(location="Stodola", description="Regál A, police 1")
location_2 = ItemLocation("Koňská", "Regál A, police 1")


class Inventory: # Třída pro správu inventáře a skladovacích míst

    def __init__(self):

        self.fasteners = []
        self.items = []
        self.fastenerslocation = []
        self.itemslocation = []



    # Pridani skladovaciho mista - fasteners, locations
    def add_fastenerslocation(self, location,):

        self.fastenerslocation.append(location)

    def add_itemslocation(self, location):

        self.itemslocation.append(location)



    # Pridani soucasti - fasteners, items
    def add_fastener(self, fastener, location):

        if location not in self.fastenerslocation:
            print("Chyba: Skladovaci misto neexistuje.")
            return

        fastener.location = location
        self.fasteners.append(fastener)

    def add_item(self, item, location):

        if location not in self.itemslocation:
            print("Chyba: Skladovaci misto neexistuje.")
            return

        item.location = location
        self.items.append(item)

    # Vyhledavani podle nazvu
    def search_by_name(self, name):

        results = []

        for fastener in self.fasteners:
            if name.lower() in fastener.name.lower():
                results.append(fastener)

        for item in self.items:
            if name.lower() in item.name.lower():
                results.append(item)

        return results


    # Filtrovani podle prumeru
    #def search_by_diameter(self, diameter):

    #    results = []

<<<<<<< Updated upstream
        for fastener in self.fasteners:
            if fastener.diameter == diameter:
                results.append(fastener)
=======
    #    for fastener in self.fasteners:
    #        if fastener.diameter == diameter:
    #            results.append(fastener)
>>>>>>> Stashed changes

    #    return results

    # Kombinovane filtrovani
    def search(self, name=None, diameter=None,
               length=None, material=None):

        results = []

        for fastener in self.fasteners:

            if name is not None:
                if name.lower() not in fastener.name.lower():
                    continue

            if diameter is not None:
                if fastener.diameter != diameter:
                    continue

            if length is not None:
                if fastener.length != length:
                    continue

            if material is not None:
                if fastener.material.lower() != material.lower():
                    continue

            results.append(fastener)

        return results

    # Presun soucasti
    def move_fastener(self, fastener, new_location):

        if fastener not in self.fasteners:
            print("Soucast neni evidovana ve skladu.")
            return

        if new_location not in self.fastenerslocation:
            print("Nove skladovaci misto neexistuje.")
            return

        fastener.location = new_location

    def move_item(self, item, new_location):

        if item not in self.items:
            print("Soucast neni evidovana ve skladu.")
            return

        if new_location not in self.itemslocation:
            print("Nove skladovaci misto neexistuje.")
            return

        item.location = new_location

    # Vypis celeho skladu
    def display_inventory(self):
    
        print("SPOJOVACÍ MATERIÁL")
    
        for fastener in self.fasteners:
            print("----------------------")
            fastener.display_info()
            print(f"Umístění: {fastener.location.location}")
    
        print("\nOSTATNÍ SOUČÁSTI")
    
        for item in self.items:
            print("----------------------")
            item.display_info()
            print(f"Umístění: {item.location.location}")
