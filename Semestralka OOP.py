#1#

class Fastener: # Třída pro reprezentaci spojovacích prvků

    def __init__(self, name, category, diameter,
                 length, material, quantity=1, application=None):

        self.name = name
        self.category = category
        self.diameter = diameter
        self.length = length
        self.material = material
        self.quantity = quantity
        self.application = application
        self.location = None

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
        print(f"Kategorie: {self.category}")
        print(f"Průměr: {self.diameter} mm")
        print(f"Délka: {self.length} mm")
        print(f"Materiál: {self.material}")
        print(f"Množství: {self.quantity} ks")
        print(f"Použití: {self.application}")


##class FastenerLocation: # Třída pro reprezentaci skladovacího místa pro spojovací prvky
#
#    def __init__(self, location, x_coordinate, y_coordinate):
#
#        self.location = location
#        self.x_coordinate = x_coordinate
#        self.y_coordinate = y_coordinate
#
#    def display_info(self):
#        print(f"Umístění: {self.location}")
#        print(f"Umístění v X: {self.x_coordinate}")
#        print(f"Umístění v Y: {self.y_coordinate}")


class Item: # Třída pro reprezentaci ostatních součástí

    def __init__(self, name, category, application, quantity=1, material=None, diameter=None, length=None):
        
        self.name = name
        self.category = category
        self.application = application
        self.quantity = quantity
        self.material = material
        self.diameter = diameter
        self.length = length
        self.location = None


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
        print(f"Kategorie: {self.category}")
        print(f"Použití: {self.application}")
        print(f"Množství: {self.quantity} ks")


##class ItemLocation: # Třída pro reprezentaci skladovacího místa pro ostatní součásti
#
#    def __init__(self, location, description):
#
#        self.location = location
#        self.description = description
#
#    def display_info(self):
#            print(f"Umístění: {self.location}")
#            print(f"Popis: {self.description}")


class StorageLocation: # Sjednocená třída pro skladovací místa

    def __init__(self, position, description,
                 x_coordinate=None, y_coordinate=None):

        self.position = position
        self.description = description
        self.x_coordinate = x_coordinate
        self.y_coordinate = y_coordinate

#    def display_info(self):                                #nahrazeno self.__str__() metodou
#        print(f"Kde: {self.position}")
#        print(f"Popis: {self.description}")
#        print(f"Souřadnice X: {self.x_coordinate}")
#        print(f"Souřadnice Y: {self.y_coordinate}")

    def __str__(self):  

            return (
                f"Kde: {self.position}, "
                f"{self.description}, "
                f"X: {self.x_coordinate}, "
                f"Y: {self.y_coordinate}"
            )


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


    # Vyhledavani podle nazvu
#    def search_by_name(self, name):
#
#        results = []
#
#        for item in self.fasteners:
#            if name.lower() in item.name.lower():
#                results.append(item)
#
#        return results

    # Filtrovani podle prumeru
    #def search_by_diameter(self, diameter):

        #results = []

    #    for fastener in self.fasteners:
    #        if fastener.diameter == diameter:
    #            results.append(fastener)

    #    return results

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

# Vytvoreni skladu
inventory = Inventory()

# Skladovaci mista
prosrouby = StorageLocation("Garáž", "Regál A", 10, 5)
prodily = StorageLocation("Koňská", "Regal B, police 1")

inventory.add_location(prosrouby)
inventory.add_location(prodily)

# Spojovaci material
m8_40_88 = Fastener(name="Šroub M8x40", category="Šroub", diameter=8, length=40,
                    material="Ocel 8.8", quantity=150)
m15_55_109 = Fastener(name="Šroub M15x55", category="Šroub", diameter=15, length=55,
                      material="Ocel 10.9", quantity=30, application="Traktor 120248")

# Ostatni soucast
carburetor = Item(name="Karburátor", category="Náhradní díly", application="Motocykl Jawa 350")
carburetor_zetor = Item(name="Karburátor Zetor", category="Náhradní díly", application="Traktor Zetor 120248", quantity=2)

# Pridani do skladu
inventory.add_fastener(m8_40_88, prosrouby)
inventory.add_fastener(m15_55_109, prosrouby)
inventory.add_item(carburetor, prodily)
inventory.add_item(carburetor_zetor, prodily)

# Test
m8_40_88.display_info()
print(m8_40_88.location)        
print("-----------------------")
m15_55_109.display_info()
print(m15_55_109.location.position) 
print("-----------------------")
carburetor.display_info()
print(carburetor.location)
print("-----------------------")
carburetor_zetor.display_info()
print(carburetor_zetor.location.position)
print("-----------------------")
inventory.display_inventory()

print("-----------------------")
print("-----------------------")

inventory.move_item(carburetor, prosrouby)
inventory.remove_fastener(m15_55_109)

inventory.display_inventory()