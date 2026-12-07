from sqlalchemy import (Table, Column, Integer, String, Float, ForeignKey, UniqueConstraint)
from sqlalchemy.orm import registry, relationship

from database import Base
from classes import (StockItem, Fastener, Bolt, Nut, Washer,
    Item, Stock, StorageLocation, StockBalance)


# Registr spravující propojení python tříd a databázových tabulek
mapperRegistry = registry(metadata=Base.metadata)

# Přetvoření původních tříd na databázovou tabulku, použito single table inheritance, objekty rozlišeny sloupcem "type" 


# Skladovací místa
LocationsTable = Table(
    "storage_locations",
    Base.metadata,

    Column("id", Integer, primary_key=True),
    Column("position", String(100), nullable=False),
    Column("description", String(250)),
    Column("x_coordinate", Float, nullable=False),
    Column("y_coordinate", Float, nullable=False),

UniqueConstraint(
        "position",
        "x_coordinate",
        "y_coordinate",
        name="unique_storage_position"
    )
)


# Skladované součásti
ItemsTable = Table(
    "stock_items",
    Base.metadata,

    Column("id", Integer, primary_key=True),
    Column("name", String(100), nullable=False),
    Column("category", String(50), nullable=False),
    Column("application", String(150)),
    Column("material", String(100)),
    Column("diameter", Float),
    Column("length", Float),
    Column("type", String(30), nullable=False), # Rozlišení objektů- Bolt, Washer...


    Column("head_type", String(50)), # Typ hlavy - Bolt(Fastener)
    Column("drive_type", String(50)),

    Column("head_shape", String(50)), # Tvar hlavy - Nut(Fastener)

    Column("washer_type", String(50)), # Typ podlozky - Washer(Fastener)

    Column("width", Float), # Stock(Item)
    Column("height", Float),
    Column("thickness", Float),

    # Vazba na skladovací místo - součást s location_id = 2 bude ve skladovacím místě s id = 2
    #Column(
    #    "location_id",
    #    Integer,
    #    ForeignKey("storage_locations.id")
    #)
)


# Množství položky na konkrétním skladovacím místě - StockBalance
BalancesTable = Table(
    "stock_balances",
    Base.metadata,

    Column("id", Integer, primary_key=True),

    Column(
        "stock_item_id",
        Integer,
        ForeignKey("stock_items.id"),
        nullable=False
    ),

    Column(
        "location_id",
        Integer,
        ForeignKey("storage_locations.id"),
        nullable=False
    ),

    Column("quantity", Integer, nullable=False, default=1),

   
    UniqueConstraint(  # Zabrání vytvoření dvou záznamů stejné položky na stejném místě 
        "stock_item_id",
        "location_id",
        name="unique_item_location"
    )
)


# Skladovací místo
StorageLocationMapper = mapperRegistry.map_imperatively( StorageLocation, LocationsTable
)


StorageLocationMapper.add_property( "balances", # Skladovací místo může obsahovat více položek
                                   
    relationship(
        StockBalance,
        back_populates="location"
    )
)


# Mapování tříd - vytvoření tabulky s atributy


# Rodičovská třída
StockItemMapper = mapperRegistry.map_imperatively(StockItem, ItemsTable,

    polymorphic_on=ItemsTable.c.type,
    polymorphic_identity="stock_item",
    exclude_properties={
        "head_type", "drive_type", "head_shape", "washer_type",
        "width", "height", "thickness"
    }
)


StockItemMapper.add_property("balances", # Položka může mít více záznamů o množství
    relationship(
        StockBalance,
        back_populates="item"
    )
)


# Třída spojovacích prvků a jejích podtříd
FastenerMapper = mapperRegistry.map_imperatively(Fastener,
                                                 
    inherits=StockItemMapper,
    polymorphic_identity="fastener"
)


BoltMapper = mapperRegistry.map_imperatively(Bolt,
                                
    inherits=FastenerMapper,
    polymorphic_identity="bolt",
    properties={
        "head_type": ItemsTable.c.head_type,
        "drive_type": ItemsTable.c.drive_type
    }
)


NutMapper = mapperRegistry.map_imperatively(Nut,
                                
    inherits=FastenerMapper,
    polymorphic_identity="nut",
    properties={
        "head_shape": ItemsTable.c.head_shape
    }
)


WasherMapper = mapperRegistry.map_imperatively(Washer,
                                
    inherits=FastenerMapper,
    polymorphic_identity="washer",
    properties={
        "washer_type": ItemsTable.c.washer_type
    }
)


# Třída součástí a jejích podtříd
ItemMapper = mapperRegistry.map_imperatively(Item,
                                             
    inherits=StockItemMapper,
    polymorphic_identity="item"
)



StockMapper = mapperRegistry.map_imperatively(Stock,
                                
    inherits=ItemMapper,
    polymorphic_identity="stock",
    properties={
        "width": ItemsTable.c.width,
        "height": ItemsTable.c.height,
        "thickness": ItemsTable.c.thickness
    }
)


# Mapování množství
StockBalanceMapper = mapperRegistry.map_imperatively(StockBalance, BalancesTable
)



StockBalanceMapper.add_property("item", # Každý záznam StockBalance odkazuje na položku
    relationship(
        StockItem,
        back_populates="balances"
    )
)

StockBalanceMapper.add_property("location", # Každý záznam StockBalance odkazuje na místo
    relationship(
        StorageLocation,
        back_populates="balances"
    )
)