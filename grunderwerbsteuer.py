"""Grunderwerbsteuersätze je Bundesland, hergeleitet aus der PLZ.

Die PLZ-Bereiche folgen keiner exakten Bundesland-Grenze (Postleitzahlen
und Verwaltungsgrenzen stimmen nicht überein), das ist daher eine
Näherung. Der ermittelte Satz ist im Formular nur ein Vorschlag und kann
jederzeit überschrieben werden. Stand der Sätze: 2025, Länder können
diese jederzeit ändern.
"""

SAETZE_PROZENT = {
    "Bayern": 3.5,
    "Sachsen": 3.5,
    "Baden-Württemberg": 5.0,
    "Bremen": 5.0,
    "Niedersachsen": 5.0,
    "Rheinland-Pfalz": 5.0,
    "Sachsen-Anhalt": 5.0,
    "Thüringen": 5.0,
    "Hamburg": 5.5,
    "Berlin": 6.0,
    "Hessen": 6.0,
    "Mecklenburg-Vorpommern": 6.0,
    "Brandenburg": 6.5,
    "Nordrhein-Westfalen": 6.5,
    "Saarland": 6.5,
    "Schleswig-Holstein": 6.5,
}

# (PLZ-Startbereich, PLZ-Endbereich, Bundesland) - aufsteigend sortiert,
# grobe Näherung anhand der ersten beiden Ziffern.
PLZ_BEREICHE = [
    (1000, 1999, "Sachsen"),
    (2000, 2999, "Sachsen"),
    (3000, 3999, "Brandenburg"),
    (4000, 4999, "Sachsen"),
    (6000, 6999, "Sachsen-Anhalt"),
    (7000, 7999, "Thüringen"),
    (8000, 9999, "Sachsen"),
    (10000, 14199, "Berlin"),
    (14200, 14999, "Brandenburg"),
    (15000, 16999, "Brandenburg"),
    (17000, 19399, "Mecklenburg-Vorpommern"),
    (19400, 19999, "Brandenburg"),
    (20000, 25999, "Hamburg"),
    (26000, 27999, "Niedersachsen"),
    (28000, 28999, "Bremen"),
    (29000, 31999, "Niedersachsen"),
    (32000, 33999, "Nordrhein-Westfalen"),
    (34000, 36999, "Hessen"),
    (37000, 37999, "Niedersachsen"),
    (38000, 39999, "Sachsen-Anhalt"),
    (40000, 48999, "Nordrhein-Westfalen"),
    (49000, 49999, "Niedersachsen"),
    (50000, 53999, "Nordrhein-Westfalen"),
    (54000, 56999, "Rheinland-Pfalz"),
    (57000, 57999, "Nordrhein-Westfalen"),
    (58000, 59999, "Nordrhein-Westfalen"),
    (60000, 65999, "Hessen"),
    (66000, 66999, "Saarland"),
    (67000, 67999, "Rheinland-Pfalz"),
    (68000, 68999, "Baden-Württemberg"),
    (69000, 69999, "Hessen"),
    (70000, 79999, "Baden-Württemberg"),
    (80000, 87999, "Bayern"),
    (88000, 88999, "Baden-Württemberg"),
    (89000, 89999, "Baden-Württemberg"),
    (90000, 97999, "Bayern"),
    (98000, 99999, "Thüringen"),
]


def bundesland_fuer_plz(plz: str):
    try:
        plz_num = int(plz)
    except (TypeError, ValueError):
        return None
    for start, ende, bundesland in PLZ_BEREICHE:
        if start <= plz_num <= ende:
            return bundesland
    return None


def grunderwerbsteuer_fuer_plz(plz: str):
    """Liefert (Bundesland, Satz-in-%) oder None, wenn die PLZ nicht
    zugeordnet werden konnte."""
    bundesland = bundesland_fuer_plz(plz)
    if not bundesland:
        return None
    return bundesland, SAETZE_PROZENT[bundesland]
