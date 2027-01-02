#!/usr/bin/env python3
"""CLI für das Immobilien-Investment-Cockpit.

Nutzt dieselbe Logik und Datenbank wie die Web-App; die Feldnamen entsprechen
denen des Web-Formulars (siehe `fields`).
"""
import argparse
import json
import math
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import airbnb  # noqa: E402
import app as web  # noqa: E402
import calculations  # noqa: E402
import db  # noqa: E402
import pdf_extractor  # noqa: E402

MONATS_FELDER = ("airbnb_sperrtage", "airbnb_auslastung", "airbnb_nachtpreis")
TEXT_FELDER = re.compile(r"name|dateiname|objekt_(adresse|kaufdatum|kuerzel)|inv\d_name")
SCHALTER = re.compile(r"airbnb_aktiv|inv\d_wertsteigernd")
STEUERLICH = ("sofort", "jahre", "ignorieren")


class CliError(Exception):
    pass


def standardwerte() -> dict:
    """Dieselben Vorbelegungen wie im Formular (templates/review.html)."""
    werte = {k: str(v) for k, v in web.DEFAULTS.items() if k != "darlehen_laufzeit_jahre"}
    werte.update(
        objekt_kaufjahr="2026", prognose_betrachtungsjahr="2029",
        airbnb_aufenthaltsdauer_naechte="3", airbnb_reinigungspauschale_erloes="80",
        airbnb_ortstaxe_pro_nacht_person="2", airbnb_personen_pro_buchung="2",
        airbnb_plattformgebuehr_pct="3", airbnb_reinigungskosten_je_wechsel="80",
        airbnb_waesche_je_buchung="40", airbnb_verwaltung_pct="0",
        airbnb_strom_monat="100", airbnb_internet_monat="35",
        airbnb_versicherung_monat="25", airbnb_software_monat="0",
    )
    for i in range(1, 5):
        werte[f"darlehen{i}_zins_pct"] = "3.5"
        werte[f"darlehen{i}_laufzeit_jahre"] = str(web.DEFAULTS["darlehen_laufzeit_jahre"])
    for i, auslastung in enumerate(airbnb.abgeleitete_auslastung_wien(), start=1):
        werte[f"airbnb_sperrtage_{i}"] = "0"
        werte[f"airbnb_auslastung_{i}"] = str(auslastung)
        werte[f"airbnb_nachtpreis_{i}"] = "100"
    return werte


def bekannte_felder() -> list:
    """Alle Schlüssel, die die Web-App tatsächlich liest."""
    gelesen = {"name": None, "dateiname": None}

    class Rekorder:
        def get(self, key, default=None):
            gelesen[key] = None
            return "on" if key == "airbnb_aktiv" else "1"

    web.form_to_inputs(Rekorder())
    return list(gelesen)


def pruefe(key: str, value: str, felder: set) -> str:
    if key not in felder:
        raise CliError(f"Unbekanntes Feld: {key} (siehe `fields`)")
    if TEXT_FELDER.fullmatch(key):
        return value
    if SCHALTER.fullmatch(key):
        if value not in ("on", "off"):
            raise CliError(f"{key}: nur on oder off")
        return value
    if re.fullmatch(r"inv\d_steuerlich", key):
        if value not in STEUERLICH:
            raise CliError(f"{key}: nur {', '.join(STEUERLICH)}")
        return value
    if re.fullmatch(r"-?[1-9]\d{0,2}(\.\d{3})+(,\d+)?", value):
        raise CliError(f"{key}={value}: bitte ohne Tausenderpunkt eingeben (z. B. 250000)")
    try:
        if not math.isfinite(float(value.replace(",", "."))):
            raise ValueError
    except ValueError:
        raise CliError(f"{key}={value}: keine Zahl") from None
    return value


def werte_aus_pdf(pfad: str):
    """Liest ein Gutachten und liefert (erkannte Werte, Formularfelder)."""
    try:
        with open(pfad, "rb") as stream:
            text = pdf_extractor.extract_text(stream)
    except Exception as exc:
        raise CliError(f"PDF konnte nicht gelesen werden: {exc}") from None
    erkannt = pdf_extractor.extract_fields(text)

    betriebskosten = erkannt.get("betriebskosten_monat")
    if betriebskosten is None and erkannt.get("bewirtschaftungskosten"):
        betriebskosten = round(erkannt["bewirtschaftungskosten"] / 12, 2)
    miete = erkannt.get("jahresnettokaltmiete")

    felder = {
        "dateiname": Path(pfad).name,
        "name": erkannt.get("adresse"),
        "objekt_adresse": erkannt.get("adresse"),
        "kaufpreis": erkannt.get("kaufpreis"),
        "objekt_wohnflaeche_qm": erkannt.get("wohnflaeche"),
        "miete_kaltmiete_monat": round(miete / 12, 2) if miete else None,
        "bk_betriebskosten_gesamt_monat": betriebskosten,
    }
    return erkannt, {k: str(v) for k, v in felder.items() if v not in (None, "")}


def eingaben(args) -> dict:
    felder = set(bekannte_felder())
    neu = {}
    if args.input:
        try:
            daten = json.loads(Path(args.input).read_text(encoding="utf-8"))
            neu.update({k: str(v) for k, v in daten.items()})
        except (OSError, ValueError, AttributeError) as exc:
            raise CliError(f"{args.input}: {exc}") from None
    for paar in args.werte:
        key, sep, value = paar.partition("=")
        if not sep:
            raise CliError(f"Erwartet feld=wert, bekommen: {paar}")
        neu[key] = value

    # Kurzform: airbnb_nachtpreis=120 gilt für alle zwölf Monate
    for prefix in MONATS_FELDER:
        if prefix in neu:
            value = neu.pop(prefix)
            for i in range(1, 13):
                neu.setdefault(f"{prefix}_{i}", value)

    werte = standardwerte()
    if args.pdf:
        werte.update(werte_aus_pdf(args.pdf)[1])
    werte.update({k: pruefe(k, v, felder) for k, v in neu.items()})
    return werte


def berechne(werte: dict):
    """Entspricht der Route /berechnen in app.py."""
    inputs = web.form_to_inputs(werte)
    if inputs["kaufpreis"] <= 0 or inputs["objekt"]["wohnflaeche_qm"] <= 0:
        raise CliError("kaufpreis und objekt_wohnflaeche_qm werden benötigt.")
    ergebnisse = calculations.berechne(inputs)
    if inputs["airbnb"]["aktiv"]:
        jahr = airbnb.berechne_jahr(inputs["airbnb"])
        heute = ergebnisse["heute_monatlich"]
        ergebnisse["airbnb"] = {
            "jahr": jahr,
            "vergleich": airbnb.vergleich_langzeit_kurzzeit(
                heute["nettokaltmiete_monat"], heute["bewirtschaftungskosten_monat"],
                jahr, ergebnisse["gesamtinvestitionskosten"],
            ),
            "steuerhinweis": airbnb.steuerliche_hinweise(jahr["gesamterloes_jahr"]),
        }
    return inputs, ergebnisse


def lade(objekt_id: int) -> dict:
    objekt = db.get_objekt(objekt_id)
    if not objekt:
        raise CliError(f"Objekt {objekt_id} nicht gefunden.")
    return objekt


# --- Ausgabe ---------------------------------------------------------------

def zahl(value, decimals=0):
    return web.eur_filter(value, decimals)


def kennzahlen(e: dict) -> list:
    h, z = e["kennzahlen_heute"], e["kennzahlen_zukunft"]
    zeilen = [("Kennzahl", "Heute", str(e["betrachtungsjahr"]))]
    for label, key, dec in (
        ("Bruttomietrendite %", "bruttomietrendite_pct", 2),
        ("Nettomietrendite %", "nettomietrendite_pct", 2),
        ("Kaufpreisfaktor", "kaufpreisfaktor", 2),
        ("Cashflow operativ / Monat €", "cashflow_operativ_monat", 2),
        ("Cashflow n. Steuern / Monat €", "cashflow_nach_steuern_monat", 2),
        ("EK-Rendite ohne Wertsteig. %", "eigenkapitalrendite_ohne_wertsteigerung_pct", 2),
        ("EK-Rendite mit Wertsteig. %", "eigenkapitalrendite_mit_wertsteigerung_pct", 2),
    ):
        zeilen.append((label, zahl(h[key], dec), zahl(z[key], dec)))
    return zeilen


def tabelle(zeilen: list) -> str:
    breiten = [max(len(str(z[i])) for z in zeilen) for i in range(len(zeilen[0]))]
    return "\n".join(
        "  ".join(str(v).ljust(b) if i == 0 else str(v).rjust(b) for i, (v, b) in enumerate(zip(z, breiten)))
        for z in zeilen
    )


def bericht(e: dict) -> str:
    text = [
        f"Gesamtinvestition: {zahl(e['gesamtinvestitionskosten'])} €"
        f"   Darlehen: {zahl(e['finanzierung']['darlehenssumme'])} €"
        f"   Rate/Monat: {zahl(e['finanzierung']['annuitaet_monat'], 2)} €",
        "",
        tabelle(kennzahlen(e)),
    ]
    if "airbnb" in e:
        v = e["airbnb"]["vergleich"]
        text += ["", f"Ergebnis/Monat  Langzeit: {zahl(v['langzeit']['ergebnis_monat'], 2)} €"
                     f"   Kurzzeit: {zahl(v['kurzzeit']['ergebnis_monat'], 2)} €"]
    return "\n".join(text)


def ausgeben(args, daten, text: str):
    print(json.dumps(daten, ensure_ascii=False, indent=2) if args.json else text)


# --- Befehle ---------------------------------------------------------------

def cmd_fields(args):
    werte = standardwerte()
    daten = {k: werte.get(k) for k in bekannte_felder()}
    ausgeben(args, daten, "\n".join(k if v is None else f"{k} = {v}" for k, v in daten.items()))


def cmd_pdf(args):
    erkannt = werte_aus_pdf(args.datei)[0]
    ausgeben(args, erkannt, "\n".join(f"{k}: {'–' if v is None else v}" for k, v in erkannt.items()))


def cmd_calc(args):
    werte = eingaben(args)
    inputs, ergebnisse = berechne(werte)
    objekt_id = None
    if args.save:
        name = werte.get("name") or inputs["objekt"]["adresse"] or "Objekt ohne Namen"
        objekt_id = db.save_objekt(name, werte.get("dateiname", ""), inputs, ergebnisse)
    text = bericht(ergebnisse) + (f"\n\nGespeichert als Objekt {objekt_id}." if objekt_id else "")
    ausgeben(args, {"id": objekt_id, "inputs": inputs, "ergebnisse": ergebnisse}, text)


def cmd_list(args):
    objekte = db.list_objekte()
    zeilen = [("Name", "ID", "Kaufpreis €", "Erstellt")] + [
        (o["name"], o["id"], zahl(o["inputs"]["kaufpreis"]), o["erstellt_am"]) for o in objekte
    ]
    ausgeben(args, objekte, tabelle(zeilen) if objekte else "Keine Objekte gespeichert.")


def cmd_show(args):
    o = lade(args.id)
    ausgeben(args, o, f"{o['name']} (ID {o['id']})\n{bericht(o['ergebnisse'])}")


def cmd_verlauf(args):
    verlauf = lade(args.id)["ergebnisse"]["verlauf"][: args.jahre]
    spalten = ("wert_immobilie", "restschuld", "cashflow_nach_steuern_jahr", "kontostand")
    zeilen = [("Jahr", "Wert", "Restschuld", "Cashflow", "Kontostand")] + [
        (v["jahr"], *(zahl(v[s]) for s in spalten)) for v in verlauf
    ]
    ausgeben(args, verlauf, tabelle(zeilen))


def cmd_vergleich(args):
    objekte = [lade(i) for i in args.ids]
    spalten = [kennzahlen(o["ergebnisse"]) for o in objekte]
    zeilen = [("Kennzahl (heute)", *(o["name"] for o in objekte))]
    zeilen += [(spalten[0][i][0], *(s[i][1] for s in spalten)) for i in range(1, len(spalten[0]))]
    ausgeben(args, objekte, tabelle(zeilen))


def cmd_delete(args):
    o = lade(args.id)
    if not args.yes:
        raise CliError(f"Löschen von '{o['name']}' (ID {o['id']}) mit --yes bestätigen.")
    db.delete_objekt(args.id)
    ausgeben(args, {"geloescht": args.id}, f"Objekt {args.id} gelöscht.")


def parser() -> argparse.ArgumentParser:
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--json", action="store_true", default=argparse.SUPPRESS, help="JSON-Ausgabe")
    common.add_argument("--db", default=argparse.SUPPRESS, help="andere Datenbankdatei")
    p = argparse.ArgumentParser(prog="cockpit", parents=[common], description="Immobilien-Cockpit CLI")
    sub = p.add_subparsers(dest="befehl", required=True)

    def add(name, func, hilfe):
        s = sub.add_parser(name, help=hilfe, parents=[common])
        s.set_defaults(func=func)
        return s

    add("fields", cmd_fields, "alle Eingabefelder mit Standardwerten")
    add("pdf", cmd_pdf, "Werte aus einem Gutachten lesen").add_argument("datei")
    calc = add("calc", cmd_calc, "Objekt berechnen")
    calc.add_argument("werte", nargs="*", metavar="feld=wert")
    calc.add_argument("--pdf", help="Gutachten zum Vorausfüllen")
    calc.add_argument("--input", help="JSON-Datei mit Feldern")
    calc.add_argument("--save", action="store_true", help="in der Datenbank speichern")
    add("list", cmd_list, "gespeicherte Objekte")
    add("show", cmd_show, "ein Objekt anzeigen").add_argument("id", type=int)
    verlauf = add("verlauf", cmd_verlauf, "Entwicklung über die Jahre")
    verlauf.add_argument("id", type=int)
    verlauf.add_argument("--jahre", type=int, default=10)
    add("vergleich", cmd_vergleich, "Objekte nebeneinander").add_argument("ids", type=int, nargs="+")
    delete = add("delete", cmd_delete, "Objekt löschen")
    delete.add_argument("id", type=int)
    delete.add_argument("--yes", action="store_true")
    return p


def main(argv=None) -> int:
    args = parser().parse_args(argv)
    args.json = getattr(args, "json", False)
    if hasattr(args, "db"):
        db.DB_PATH = Path(args.db)
    try:
        db.init_db()
        args.func(args)
    except CliError as exc:
        print(json.dumps({"fehler": str(exc)}, ensure_ascii=False) if args.json else f"Fehler: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
