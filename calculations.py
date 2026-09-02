"""Kennzahlen-Berechnung fuer ein Renditeobjekt.

Alle Inputs sind bereits als float/int aufbereitet (siehe app.py).
"""


def calculate(data: dict) -> dict:
    kaufpreis = data["kaufpreis"]
    wohnflaeche = data.get("wohnflaeche") or 0
    jahresnettokaltmiete = data["jahresnettokaltmiete"]
    bewirtschaftungskosten = data.get("bewirtschaftungskosten") or 0

    grunderwerbsteuer_pct = data.get("grunderwerbsteuer_pct", 0)
    notar_grundbuch_pct = data.get("notar_grundbuch_pct", 0)
    makler_pct = data.get("makler_pct", 0)

    eigenkapital = data.get("eigenkapital", 0)
    zinssatz_pct = data.get("zinssatz_pct", 0)
    tilgungssatz_pct = data.get("tilgungssatz_pct", 0)
    hausgeld_nicht_umlagefaehig_monat = data.get("hausgeld_nicht_umlagefaehig_monat", 0)
    instandhaltungsruecklage_qm_jahr = data.get("instandhaltungsruecklage_qm_jahr", 0)

    kaufnebenkosten_pct = grunderwerbsteuer_pct + notar_grundbuch_pct + makler_pct
    kaufnebenkosten = kaufpreis * kaufnebenkosten_pct / 100
    gesamtkaufpreis = kaufpreis + kaufnebenkosten

    kaufpreis_pro_qm = kaufpreis / wohnflaeche if wohnflaeche else None

    bruttomietrendite_pct = (
        jahresnettokaltmiete / kaufpreis * 100 if kaufpreis else None
    )
    nettomietrendite_pct = (
        (jahresnettokaltmiete - bewirtschaftungskosten) / gesamtkaufpreis * 100
        if gesamtkaufpreis else None
    )
    kaufpreisfaktor = (
        kaufpreis / jahresnettokaltmiete if jahresnettokaltmiete else None
    )

    darlehen = max(gesamtkaufpreis - eigenkapital, 0)
    annuitaet_jahr = darlehen * (zinssatz_pct + tilgungssatz_pct) / 100
    annuitaet_monat = annuitaet_jahr / 12

    instandhaltungsruecklage_jahr = instandhaltungsruecklage_qm_jahr * wohnflaeche
    instandhaltungsruecklage_monat = instandhaltungsruecklage_jahr / 12

    kaltmiete_monat = jahresnettokaltmiete / 12

    cashflow_monat = (
        kaltmiete_monat
        - annuitaet_monat
        - hausgeld_nicht_umlagefaehig_monat
        - instandhaltungsruecklage_monat
    )
    cashflow_jahr = cashflow_monat * 12

    eigenkapitalrendite_pct = (
        cashflow_jahr / eigenkapital * 100 if eigenkapital else None
    )

    return {
        "kaufnebenkosten_pct": round(kaufnebenkosten_pct, 2),
        "kaufnebenkosten": round(kaufnebenkosten, 2),
        "gesamtkaufpreis": round(gesamtkaufpreis, 2),
        "kaufpreis_pro_qm": round(kaufpreis_pro_qm, 2) if kaufpreis_pro_qm else None,
        "bruttomietrendite_pct": round(bruttomietrendite_pct, 2) if bruttomietrendite_pct is not None else None,
        "nettomietrendite_pct": round(nettomietrendite_pct, 2) if nettomietrendite_pct is not None else None,
        "kaufpreisfaktor": round(kaufpreisfaktor, 2) if kaufpreisfaktor is not None else None,
        "darlehen": round(darlehen, 2),
        "annuitaet_monat": round(annuitaet_monat, 2),
        "annuitaet_jahr": round(annuitaet_jahr, 2),
        "instandhaltungsruecklage_monat": round(instandhaltungsruecklage_monat, 2),
        "kaltmiete_monat": round(kaltmiete_monat, 2),
        "cashflow_monat": round(cashflow_monat, 2),
        "cashflow_jahr": round(cashflow_jahr, 2),
        "eigenkapitalrendite_pct": round(eigenkapitalrendite_pct, 2) if eigenkapitalrendite_pct is not None else None,
    }
