"""Kurzzeitvermietungs-Rechner (Airbnb) - Vergleichsrechnung zur Langzeitvermietung.

Formeln anhand des Beispiels aus der Vorlage (Jänner: 31 Tage, 41,2 %
Auslastung, 100 €/Nacht, 3 Nächte Ø Aufenthalt, 80 € Reinigungspauschale)
auf den Euro genau zurückgerechnet.
"""

MONATE = ["Jän", "Feb", "Mär", "Apr", "Mai", "Jun", "Jul", "Aug", "Sep", "Okt", "Nov", "Dez"]
TAGE_IM_MONAT = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]

# WienTourismus / MA 23 - Zimmerauslastung Hotels Wien 2025 (Referenz für Default-Werte)
ZIMMERAUSLASTUNG_HOTELS_WIEN_PCT = [48.5, 52.0, 57.7, 76.8, 73.8, 71.9, 73.0, 78.0, 74.0, 77.2, 73.5, 89.8]
NIVEAU_KURZZEIT_GEGENUEBER_HOTELLERIE_PCT = 85.0


def abgeleitete_auslastung_wien():
    return [round(a * NIVEAU_KURZZEIT_GEGENUEBER_HOTELLERIE_PCT / 100, 1) for a in ZIMMERAUSLASTUNG_HOTELS_WIEN_PCT]


def berechne_monat(monat_index: int, sperrtage: float, auslastung_pct: float, nachtpreis: float,
                    aufenthaltsdauer_naechte: float, reinigungspauschale_erlös: float,
                    ortstaxe_pro_nacht_person: float, personen_pro_buchung: float,
                    plattformgebuehr_pct: float, reinigungskosten_je_wechsel: float,
                    wäsche_je_buchung: float, verwaltung_pct: float,
                    fixkosten_monat: float) -> dict:
    tage = TAGE_IM_MONAT[monat_index]
    verfuegbare_naechte = max(tage - sperrtage, 0)
    belegte_naechte = verfuegbare_naechte * auslastung_pct / 100
    beherbergungserloes = belegte_naechte * nachtpreis
    anzahl_buchungen = belegte_naechte / aufenthaltsdauer_naechte if aufenthaltsdauer_naechte else 0
    reinigungserloese = anzahl_buchungen * reinigungspauschale_erlös
    gesamterloes = beherbergungserloes + reinigungserloese
    ortstaxe = belegte_naechte * ortstaxe_pro_nacht_person * personen_pro_buchung

    plattformgebuehr = gesamterloes * plattformgebuehr_pct / 100
    reinigungskosten = anzahl_buchungen * reinigungskosten_je_wechsel
    waesche = anzahl_buchungen * wäsche_je_buchung
    verwaltung = gesamterloes * verwaltung_pct / 100

    summe_betriebskosten = plattformgebuehr + reinigungskosten + waesche + verwaltung + fixkosten_monat
    betriebsergebnis = gesamterloes - summe_betriebskosten

    return {
        "monat": MONATE[monat_index],
        "verfuegbare_naechte": round(verfuegbare_naechte, 1),
        "belegte_naechte": round(belegte_naechte, 1),
        "beherbergungserloes": round(beherbergungserloes, 2),
        "anzahl_buchungen": round(anzahl_buchungen, 1),
        "reinigungserloese": round(reinigungserloese, 2),
        "gesamterloes": round(gesamterloes, 2),
        "ortstaxe": round(ortstaxe, 2),
        "summe_betriebskosten": round(-summe_betriebskosten, 2),
        "betriebsergebnis": round(betriebsergebnis, 2),
    }


def berechne_jahr(inputs: dict) -> dict:
    """inputs: {sperrtage[12], auslastung_pct[12], nachtpreis[12],
    aufenthaltsdauer_naechte, reinigungspauschale_erloes, ortstaxe_pro_nacht_person,
    personen_pro_buchung, plattformgebuehr_pct, reinigungskosten_je_wechsel,
    waesche_je_buchung, verwaltung_pct, fixkosten_monat}"""
    monate = []
    for i in range(12):
        monate.append(berechne_monat(
            i,
            inputs["sperrtage"][i],
            inputs["auslastung_pct"][i],
            inputs["nachtpreis"][i],
            inputs["aufenthaltsdauer_naechte"],
            inputs["reinigungspauschale_erloes"],
            inputs["ortstaxe_pro_nacht_person"],
            inputs["personen_pro_buchung"],
            inputs["plattformgebuehr_pct"],
            inputs["reinigungskosten_je_wechsel"],
            inputs["waesche_je_buchung"],
            inputs["verwaltung_pct"],
            inputs["fixkosten_monat"],
        ))

    gesamterloes_jahr = sum(m["gesamterloes"] for m in monate)
    betriebskosten_jahr = sum(m["summe_betriebskosten"] for m in monate)
    betriebsergebnis_jahr = sum(m["betriebsergebnis"] for m in monate)

    return {
        "monate": monate,
        "gesamterloes_jahr": round(gesamterloes_jahr, 2),
        "gesamterloes_pro_monat": round(gesamterloes_jahr / 12, 2),
        "betriebskosten_jahr": round(betriebskosten_jahr, 2),
        "betriebskosten_pro_monat": round(betriebskosten_jahr / 12, 2),
        "betriebsergebnis_jahr": round(betriebsergebnis_jahr, 2),
        "betriebsergebnis_pro_monat": round(betriebsergebnis_jahr / 12, 2),
    }


def vergleich_langzeit_kurzzeit(nettokaltmiete_monat: float, bewirtschaftungskosten_monat: float,
                                 airbnb_ergebnis: dict, gesamtinvestitionskosten: float) -> dict:
    lz_erloes = nettokaltmiete_monat
    kz_erloes = airbnb_ergebnis["gesamterloes_pro_monat"]
    lz_kosten = bewirtschaftungskosten_monat
    kz_kosten = airbnb_ergebnis["betriebskosten_pro_monat"]

    lz_ergebnis = lz_erloes - lz_kosten
    kz_ergebnis = kz_erloes - kz_kosten

    lz_bruttorendite = lz_erloes * 12 / gesamtinvestitionskosten * 100 if gesamtinvestitionskosten else None
    kz_bruttorendite = kz_erloes * 12 / gesamtinvestitionskosten * 100 if gesamtinvestitionskosten else None
    lz_nettorendite = lz_ergebnis * 12 / gesamtinvestitionskosten * 100 if gesamtinvestitionskosten else None
    kz_nettorendite = kz_ergebnis * 12 / gesamtinvestitionskosten * 100 if gesamtinvestitionskosten else None

    return {
        "langzeit": {
            "erloes_monat": round(lz_erloes, 2), "erloes_jahr": round(lz_erloes * 12, 2),
            "kosten_monat": round(lz_kosten, 2),
            "ergebnis_monat": round(lz_ergebnis, 2), "ergebnis_jahr": round(lz_ergebnis * 12, 2),
            "bruttorendite_pct": round(lz_bruttorendite, 2) if lz_bruttorendite is not None else None,
            "nettorendite_pct": round(lz_nettorendite, 2) if lz_nettorendite is not None else None,
        },
        "kurzzeit": {
            "erloes_monat": round(kz_erloes, 2), "erloes_jahr": round(kz_erloes * 12, 2),
            "kosten_monat": round(kz_kosten, 2),
            "ergebnis_monat": round(kz_ergebnis, 2), "ergebnis_jahr": round(kz_ergebnis * 12, 2),
            "bruttorendite_pct": round(kz_bruttorendite, 2) if kz_bruttorendite is not None else None,
            "nettorendite_pct": round(kz_nettorendite, 2) if kz_nettorendite is not None else None,
        },
        "differenz_ergebnis_monat": round(kz_ergebnis - lz_ergebnis, 2),
    }


KLEINUNTERNEHMERGRENZE_BRUTTO = 55000
TOLERANZGRENZE_PCT = 10


def steuerliche_hinweise(umsatz_jahr: float) -> dict:
    toleranzgrenze = KLEINUNTERNEHMERGRENZE_BRUTTO * (1 + TOLERANZGRENZE_PCT / 100)
    return {
        "umsatz_jahr": round(umsatz_jahr, 2),
        "kleinunternehmergrenze": KLEINUNTERNEHMERGRENZE_BRUTTO,
        "toleranzgrenze": round(toleranzgrenze, 2),
        "kleinunternehmerregelung_anwendbar": umsatz_jahr <= toleranzgrenze,
    }
