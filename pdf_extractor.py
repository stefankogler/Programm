"""Liest Immobilien-Gutachten (PDF) ein und versucht, die wichtigsten
Kennzahlen automatisch herauszulesen.

Gutachten sind in Aufbau und Formulierung sehr unterschiedlich, daher ist
das hier eine Heuristik auf Basis von Stichworten und Regex-Mustern -
kein zuverlässiges Parsing. Die erkannten Werte werden dem Nutzer in einem
Formular zur Kontrolle/Korrektur vorgelegt, bevor gerechnet wird.
"""
import re

import pdfplumber

# Reihenfolge der Labels ist relevant: zuerst die spezifischsten Begriffe.
LABELS = {
    "kaufpreis": [
        r"verkehrswert", r"marktwert", r"beleihungswert", r"kaufpreis",
    ],
    "wohnflaeche": [
        r"wohnfl[aä]che", r"wohn-\s*und\s*nutzfl[aä]che",
    ],
    "grundstuecksflaeche": [
        r"grundst[uü]cksfl[aä]che", r"grundst[uü]cksgr[oö][ßs]e",
    ],
    "baujahr": [
        r"baujahr",
    ],
    "zimmer": [
        r"zimmeranzahl", r"anzahl der zimmer", r"zimmer",
    ],
    "jahresnettokaltmiete": [
        r"jahresnettokaltmiete", r"jahresrohertrag", r"nettokaltmiete\s*\(?jahr",
    ],
    "kaltmiete_monat": [
        r"monatliche\s*nettokaltmiete", r"kaltmiete\s*(?:pro|je|/)\s*monat",
        r"nettokaltmiete",
    ],
    "bewirtschaftungskosten": [
        r"bewirtschaftungskosten",
    ],
}

CURRENCY_RE = re.compile(
    r"(\d{1,3}(?:\.\d{3})*(?:,\d{1,2})?|\d+(?:,\d{1,2})?)\s*(?:€|eur\b)",
    re.IGNORECASE,
)
NUMBER_ONLY_RE = re.compile(r"(\d{1,3}(?:\.\d{3})*(?:,\d{1,2})?|\d+(?:,\d{1,2})?)")
AREA_RE = re.compile(r"(\d{1,4}(?:[.,]\d{1,2})?)\s*(?:m\s*²|m2|qm)", re.IGNORECASE)
YEAR_RE = re.compile(r"\b(1[8-9]\d{2}|20[0-4]\d)\b")
PLZ_ORT_RE = re.compile(r"\b(\d{5})\s+([A-ZÄÖÜ][a-zäöüß\-]+(?:\s[A-ZÄÖÜ][a-zäöüß\-]+)*)")
ZIMMER_RE = re.compile(r"(\d{1,2}(?:,\d)?)\s*Zimmer", re.IGNORECASE)


def parse_german_number(raw: str):
    """'350.000,50' -> 350000.5 ; '1200' -> 1200.0"""
    if raw is None:
        return None
    s = raw.strip().replace(".", "").replace(",", ".")
    try:
        return float(s)
    except ValueError:
        return None


def extract_text(file_stream) -> str:
    text_parts = []
    with pdfplumber.open(file_stream) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text() or ""
            text_parts.append(page_text)
    return "\n".join(text_parts)


def _find_near_label(text: str, label_patterns, value_re, group=1, window=200):
    """Sucht nach einem der Label-Patterns und extrahiert den ersten
    Wert (value_re) in einem Fenster von `window` Zeichen danach."""
    for label in label_patterns:
        for match in re.finditer(label, text, re.IGNORECASE):
            start = match.end()
            snippet = text[start:start + window]
            value_match = value_re.search(snippet)
            if value_match:
                return value_match.group(group)
    return None


def extract_address(text: str):
    match = PLZ_ORT_RE.search(text)
    if match:
        return f"{match.group(1)} {match.group(2)}"
    return None


def extract_fields(text: str) -> dict:
    result = {}

    raw = _find_near_label(text, LABELS["kaufpreis"], CURRENCY_RE)
    if not raw:
        raw = _find_near_label(text, LABELS["kaufpreis"], NUMBER_ONLY_RE)
    result["kaufpreis"] = parse_german_number(raw)

    raw = _find_near_label(text, LABELS["wohnflaeche"], AREA_RE)
    result["wohnflaeche"] = parse_german_number(raw)

    raw = _find_near_label(text, LABELS["grundstuecksflaeche"], AREA_RE)
    result["grundstuecksflaeche"] = parse_german_number(raw)

    raw = _find_near_label(text, LABELS["baujahr"], YEAR_RE)
    result["baujahr"] = int(raw) if raw else None

    raw = _find_near_label(text, LABELS["zimmer"], ZIMMER_RE)
    result["zimmer"] = parse_german_number(raw)

    raw = _find_near_label(text, LABELS["jahresnettokaltmiete"], CURRENCY_RE)
    if not raw:
        raw = _find_near_label(text, LABELS["jahresnettokaltmiete"], NUMBER_ONLY_RE)
    result["jahresnettokaltmiete"] = parse_german_number(raw)

    if not result["jahresnettokaltmiete"]:
        raw = _find_near_label(text, LABELS["kaltmiete_monat"], CURRENCY_RE)
        if not raw:
            raw = _find_near_label(text, LABELS["kaltmiete_monat"], NUMBER_ONLY_RE)
        monat = parse_german_number(raw)
        if monat:
            result["jahresnettokaltmiete"] = round(monat * 12, 2)

    raw = _find_near_label(text, LABELS["bewirtschaftungskosten"], CURRENCY_RE)
    if not raw:
        raw = _find_near_label(text, LABELS["bewirtschaftungskosten"], NUMBER_ONLY_RE)
    result["bewirtschaftungskosten"] = parse_german_number(raw)

    result["adresse"] = extract_address(text)

    return result
