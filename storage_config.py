# definování úložných prostorů

RACKS = {
    "Regál A": {
        "x_range": range(1, 6),
        "y_range": range(1, 5),
    },
    "Regál B": {
        "x_range": range(1, 4),
        "y_range": range(1, 7),
    },
}


def get_storage_locations():
    """Vrátí seznam všech konkrétních skladovacích pozic."""

    locations = []

    for rack_name, config in RACKS.items():

        for x in config["x_range"]:

            for y in config["y_range"]:

                locations.append({
                    "position": rack_name,
                    "description": None,
                    "x_coordinate": x,
                    "y_coordinate": y,
                })

    return locations

