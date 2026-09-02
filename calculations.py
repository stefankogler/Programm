"""Österreichisches Immobilien-Investment-Cockpit - Berechnungsengine.

Nachgebaut nach einer vom Nutzer bereitgestellten Excel-Vorlage
("Cockpit"-Rechner für Renditeobjekte in Österreich). Die Formeln wurden
anhand eines vollständigen Beispiels aus der Vorlage (Kaufpreis 100.000 €,
Nordwestbahnstraße Wien) auf den Euro genau zurückgerechnet und
gegengeprüft. Eine Ausnahme: die Kennzahl "Zinsänderungsrisiko" war im
kopierten Text nicht widerspruchsfrei rekonstruierbar (siehe
`zinsaenderungsrisiko()`) - dort wird eine plausible, klar gekennzeichnete
Ersatzformel verwendet.

Grunderwerbsteuer in Österreich ist pauschal 3,5 % vom Kaufpreis
(anders als in Deutschland, wo der Satz je Bundesland variiert).
"""

GRUNDERWERBSTEUER_PCT_DEFAULT = 3.5
NOTAR_PCT_DEFAULT = 1.5
GRUNDBUCH_PCT_DEFAULT = 1.1
PFANDRECHT_PCT_DEFAULT = 1.2
MAKLER_PCT_DEFAULT = 3.0

AFA_SATZ_PCT_DEFAULT = 1.5
AFA_SATZ_GEWERBLICH_PCT = 2.5  # bei gewerblicher Kurzzeitvermietung
ANTEIL_GEBAEUDE_PCT_DEFAULT = 80.0

MIETAUSFALL_PCT_DEFAULT = 3.0
EIGENE_INSTANDHALTUNG_PRO_QM_JAHR_DEFAULT = 10.0

KOSTENSTEIGERUNG_PCT_DEFAULT = 2.0
MIETSTEIGERUNG_PCT_DEFAULT = 3.0
WERTSTEIGERUNG_PCT_DEFAULT = 3.0

# Instandsetzungsaufwand bei Wohngebäuden ist in Österreich zwingend auf
# 15 Jahre zu verteilen (§ 28 Abs. 2 EStG) - Standardwert für das einfache
# Sanierungskosten-Feld.
SANIERUNG_AFA_JAHRE_DEFAULT = 15


# ---------------------------------------------------------------------------
# Kaufnebenkosten
# ---------------------------------------------------------------------------

def berechne_kaufnebenkosten(kaufpreis: float, darlehenssumme: float, pct: dict) -> dict:
    """Kaufnebenkosten. Alle Prozentsätze beziehen sich auf den Kaufpreis,
    AUSSER der Pfandrechtseintragungsgebühr - die bezieht sich auf die
    Darlehenssumme (Grundbucheintrag des Pfandrechts für die Bank)."""
    makler = kaufpreis * pct.get("makler", 0) / 100
    notar = kaufpreis * pct.get("notar", 0) / 100
    grundbuch = kaufpreis * pct.get("grundbuch", 0) / 100
    grunderwerbsteuer = kaufpreis * pct.get("grunderwerbsteuer", 0) / 100
    sonstige = kaufpreis * pct.get("sonstige", 0) / 100
    pfandrecht = darlehenssumme * pct.get("pfandrecht", 0) / 100

    ohne_pfandrecht = makler + notar + grundbuch + grunderwerbsteuer + sonstige
    summe = ohne_pfandrecht + pfandrecht

    return {
        "makler": round(makler, 2),
        "notar": round(notar, 2),
        "grundbuch": round(grundbuch, 2),
        "grunderwerbsteuer": round(grunderwerbsteuer, 2),
        "sonstige": round(sonstige, 2),
        "pfandrecht": round(pfandrecht, 2),
        "summe_ohne_pfandrecht": round(ohne_pfandrecht, 2),
        "summe": round(summe, 2),
    }


# ---------------------------------------------------------------------------
# Anfängliche Investitionen (Sanierungsplaner)
# ---------------------------------------------------------------------------

def berechne_investitionen(investitionen: list, kaufpreis: float) -> dict:
    """investitionen: Liste von {name, kosten, steuerlich, jahre, wertsteigernd}
    steuerlich in {"sofort", "jahre", "ignorieren"}."""
    kosten_gesamt = 0.0
    sofort_abzugsfaehig = 0.0
    afa_pro_jahr = 0.0
    wertsteigernd_gesamt = 0.0

    for item in investitionen:
        kosten = item.get("kosten", 0) or 0
        kosten_gesamt += kosten
        steuerlich = item.get("steuerlich", "ignorieren")
        if steuerlich == "sofort":
            sofort_abzugsfaehig += kosten
        elif steuerlich == "jahre":
            jahre = item.get("jahre") or 1
            afa_pro_jahr += kosten / jahre
        if item.get("wertsteigernd"):
            wertsteigernd_gesamt += kosten

    neuer_wert = kaufpreis + wertsteigernd_gesamt

    return {
        "kosten_gesamt": round(kosten_gesamt, 2),
        "sofort_abzugsfaehig_gesamt": round(sofort_abzugsfaehig, 2),
        "afa_pro_jahr": round(afa_pro_jahr, 2),
        "wertsteigernd_gesamt": round(wertsteigernd_gesamt, 2),
        "neuer_wert": round(neuer_wert, 2),
    }


# ---------------------------------------------------------------------------
# AfA-Basis (Abschreibungsbemessungsgrundlage Gebäude)
# ---------------------------------------------------------------------------

def berechne_afa_basis_gebaeude(kaufpreis: float, kaufnebenkosten_ohne_pfandrecht: float,
                                 anteil_gebaeude_pct: float) -> float:
    basis = (kaufpreis + kaufnebenkosten_ohne_pfandrecht) * anteil_gebaeude_pct / 100
    return round(basis, 2)


# ---------------------------------------------------------------------------
# Miete
# ---------------------------------------------------------------------------

def berechne_nettokaltmiete(kaltmiete_monat: float, stellplatz_miete: float,
                             anzahl_stellplaetze: int, sonstige_miete: float) -> float:
    return round(
        kaltmiete_monat
        + stellplatz_miete * anzahl_stellplaetze
        + sonstige_miete,
        2,
    )


# ---------------------------------------------------------------------------
# Bewirtschaftungskosten (für ein gegebenes Jahr, ggf. bereits hochgerechnet)
# ---------------------------------------------------------------------------

def berechne_bewirtschaftungskosten(
    betriebskosten_gesamt: float,
    davon_reparaturruecklage: float,
    sonstige_umlegbar: float,
    eigene_instandhaltung_monat: float,
    mietausfall_pct: float,
    sonstige_nicht_umlegbar: float,
    bruttokaltmiete: float,
) -> dict:
    umlegbare_betriebskosten = betriebskosten_gesamt - davon_reparaturruecklage
    umlegbar_gesamt = umlegbare_betriebskosten + sonstige_umlegbar

    mietausfall = bruttokaltmiete * mietausfall_pct / 100
    nicht_umlegbar_gesamt = (
        davon_reparaturruecklage
        + eigene_instandhaltung_monat
        + mietausfall
        + sonstige_nicht_umlegbar
    )

    return {
        "umlegbare_betriebskosten": round(umlegbare_betriebskosten, 2),
        "umlegbar_gesamt": round(umlegbar_gesamt, 2),
        "mietausfall": round(mietausfall, 2),
        "nicht_umlegbar_gesamt": round(nicht_umlegbar_gesamt, 2),
        "gesamt": round(umlegbar_gesamt + nicht_umlegbar_gesamt, 2),
    }


# ---------------------------------------------------------------------------
# Finanzierung: bis zu 4 Darlehenstranchen, klassisches Annuitätendarlehen
# mit fester Laufzeit (statt fest vorgegebener Anfangstilgung) - die Annuität
# wird so berechnet, dass das Darlehen nach genau `laufzeit_jahre` Jahren
# vollständig getilgt ist (Standard-Rentenbarwert-Formel).
# ---------------------------------------------------------------------------

LAUFZEIT_JAHRE_DEFAULT = 25


def darlehen_annuitaet_jahr(summe: float, zins_pct: float, laufzeit_jahre: int) -> float:
    zins_rate = zins_pct / 100
    if laufzeit_jahre <= 0:
        return summe
    if zins_rate == 0:
        return summe / laufzeit_jahre
    return summe * zins_rate / (1 - (1 + zins_rate) ** (-laufzeit_jahre))


def darlehen_amortisation(summe: float, zins_pct: float, laufzeit_jahre: int, jahre: int):
    """Simuliert ein Annuitätendarlehen über `jahre` volle Jahre (Index 0 =
    Kaufjahr), das nach `laufzeit_jahre` Jahren vollständig getilgt ist.
    Gibt für jedes Jahr {opening, zinsen, tilgung, closing} zurück."""
    annuitaet = darlehen_annuitaet_jahr(summe, zins_pct, laufzeit_jahre)
    zins_rate = zins_pct / 100
    balance = summe
    verlauf = []
    volltilgung_jahr_index = None
    for i in range(jahre):
        opening = balance
        if opening <= 0:
            verlauf.append({"opening": 0.0, "zinsen": 0.0, "tilgung": 0.0, "closing": 0.0})
            continue
        zinsen = opening * zins_rate
        tilgung = annuitaet - zinsen
        if tilgung > opening:
            tilgung = opening
        closing = opening - tilgung
        if closing < 0.005:
            closing = 0.0
            if volltilgung_jahr_index is None:
                volltilgung_jahr_index = i
        verlauf.append({
            "opening": round(opening, 2),
            "zinsen": round(zinsen, 2),
            "tilgung": round(tilgung, 2),
            "closing": round(closing, 2),
        })
        balance = closing
    return verlauf, volltilgung_jahr_index


def berechne_finanzierung(darlehen_liste: list, jahre: int):
    """darlehen_liste: Liste aktiver Darlehen [{summe, zins_pct, laufzeit_jahre}].
    Gibt kombinierten Jahresverlauf (Summe über alle Tranchen) sowie
    Kennzahlen je Tranche zurück."""
    aktive = [d for d in darlehen_liste if d.get("summe", 0) > 0]
    summe_gesamt = sum(d["summe"] for d in aktive)

    tranchen = []
    kombiniert = [{"opening": 0.0, "zinsen": 0.0, "tilgung": 0.0, "closing": 0.0} for _ in range(jahre)]

    for d in aktive:
        verlauf, volltilgung_idx = darlehen_amortisation(
            d["summe"], d["zins_pct"], d["laufzeit_jahre"], jahre
        )
        annuitaet_jahr = darlehen_annuitaet_jahr(d["summe"], d["zins_pct"], d["laufzeit_jahre"])
        # anfängliche Tilgungsrate im ersten Jahr, nur zur Information (kein Eingabewert mehr)
        tilgung_jahr1_pct = (annuitaet_jahr - d["summe"] * d["zins_pct"] / 100) / d["summe"] * 100
        tranchen.append({
            "summe": d["summe"],
            "zins_pct": d["zins_pct"],
            "laufzeit_jahre": d["laufzeit_jahre"],
            "tilgung_jahr1_pct": round(tilgung_jahr1_pct, 2),
            "annuitaet_jahr": round(annuitaet_jahr, 2),
            "volltilgung_jahr_index": volltilgung_idx,
        })
        for i in range(jahre):
            kombiniert[i]["opening"] += verlauf[i]["opening"]
            kombiniert[i]["zinsen"] += verlauf[i]["zinsen"]
            kombiniert[i]["tilgung"] += verlauf[i]["tilgung"]
            kombiniert[i]["closing"] += verlauf[i]["closing"]

    if summe_gesamt > 0:
        zins_gewichtet = sum(d["summe"] * d["zins_pct"] for d in aktive) / summe_gesamt
        tilgung_gewichtet = sum(t["summe"] * t["tilgung_jahr1_pct"] for t in tranchen) / summe_gesamt
        laufzeit_gewichtet = sum(d["summe"] * d["laufzeit_jahre"] for d in aktive) / summe_gesamt
    else:
        zins_gewichtet = 0.0
        tilgung_gewichtet = 0.0
        laufzeit_gewichtet = 0.0

    annuitaet_jahr_gesamt = sum(t["annuitaet_jahr"] for t in tranchen)

    return {
        "darlehenssumme": round(summe_gesamt, 2),
        "zins_gewichtet_pct": round(zins_gewichtet, 2),
        "tilgung_gewichtet_pct": round(tilgung_gewichtet, 2),
        "laufzeit_gewichtet_jahre": round(laufzeit_gewichtet, 1),
        "annuitaet_jahr": round(annuitaet_jahr_gesamt, 2),
        "annuitaet_monat": round(annuitaet_jahr_gesamt / 12, 2),
        "tranchen": tranchen,
        "verlauf": kombiniert,
    }


# ---------------------------------------------------------------------------
# Jahressimulation: Miete, Kosten, Zinsen/Tilgung, AfA, Steuer, Cashflow
# ---------------------------------------------------------------------------

def simuliere_jahr(basis: dict, prognose: dict, finanzierung_verlauf: list, jahr_index: int) -> dict:
    """basis: statische Jahr-0-Werte (nettokaltmiete_monat, betriebskosten_gesamt_monat,
    davon_reparaturruecklage_monat, sonstige_umlegbar_monat, eigene_instandhaltung_monat,
    mietausfall_pct, sonstige_nicht_umlegbar_monat, afa_monat, grenzsteuersatz_pct).
    prognose: {kostensteigerung_pct, mietsteigerung_pct}."""
    mietfaktor = (1 + prognose["mietsteigerung_pct"] / 100) ** jahr_index
    kostenfaktor = (1 + prognose["kostensteigerung_pct"] / 100) ** jahr_index

    nettokaltmiete = basis["nettokaltmiete_monat"] * mietfaktor
    betriebskosten_gesamt = basis["betriebskosten_gesamt_monat"] * kostenfaktor
    reparaturruecklage = basis["davon_reparaturruecklage_monat"] * kostenfaktor
    sonstige_umlegbar = basis["sonstige_umlegbar_monat"] * kostenfaktor
    eigene_instandhaltung = basis["eigene_instandhaltung_monat"] * kostenfaktor
    sonstige_nicht_umlegbar = basis["sonstige_nicht_umlegbar_monat"] * kostenfaktor

    umlegbare_betriebskosten = betriebskosten_gesamt - reparaturruecklage
    bruttokaltmiete = nettokaltmiete + umlegbare_betriebskosten + sonstige_umlegbar

    mietausfall = bruttokaltmiete * basis["mietausfall_pct"] / 100
    nicht_umlegbar_gesamt = reparaturruecklage + eigene_instandhaltung + mietausfall + sonstige_nicht_umlegbar
    umlegbar_gesamt = umlegbare_betriebskosten + sonstige_umlegbar
    bewirtschaftungskosten_gesamt = umlegbar_gesamt + nicht_umlegbar_gesamt

    fin = finanzierung_verlauf[jahr_index] if jahr_index < len(finanzierung_verlauf) else {"zinsen": 0, "tilgung": 0}
    zinsen_jahr = fin["zinsen"]
    tilgung_jahr = fin["tilgung"]

    cashflow_operativ_jahr = (bruttokaltmiete - bewirtschaftungskosten_gesamt) * 12 - zinsen_jahr - tilgung_jahr

    afa_jahr = basis["afa_monat"] * 12
    betriebskosten_ohne_eigene_ruecklage_jahr = betriebskosten_gesamt * 12
    zu_versteuernder_cashflow_jahr = (
        bruttokaltmiete * 12 - betriebskosten_ohne_eigene_ruecklage_jahr - zinsen_jahr - afa_jahr
    )
    steuern_jahr = zu_versteuernder_cashflow_jahr * basis["grenzsteuersatz_pct"] / 100
    cashflow_nach_steuern_jahr = cashflow_operativ_jahr - steuern_jahr

    return {
        "jahr_index": jahr_index,
        "nettokaltmiete_monat": round(nettokaltmiete, 2),
        "bruttokaltmiete_monat": round(bruttokaltmiete, 2),
        "nettokaltmiete_jahr": round(nettokaltmiete * 12, 2),
        "bewirtschaftungskosten_monat": round(bewirtschaftungskosten_gesamt, 2),
        "zinsen_monat": round(zinsen_jahr / 12, 2),
        "tilgung_monat": round(tilgung_jahr / 12, 2),
        "zinsen_jahr": round(zinsen_jahr, 2),
        "tilgung_jahr": round(tilgung_jahr, 2),
        "afa_monat": round(afa_jahr / 12, 2),
        "cashflow_operativ_monat": round(cashflow_operativ_jahr / 12, 2),
        "cashflow_operativ_jahr": round(cashflow_operativ_jahr, 2),
        "zu_versteuernder_cashflow_jahr": round(zu_versteuernder_cashflow_jahr, 2),
        "steuern_jahr": round(steuern_jahr, 2),
        "steuern_monat": round(steuern_jahr / 12, 2),
        "cashflow_nach_steuern_monat": round(cashflow_nach_steuern_jahr / 12, 2),
        "cashflow_nach_steuern_jahr": round(cashflow_nach_steuern_jahr, 2),
        "restschuld_jahresende": round(fin.get("closing", 0), 2),
    }


# ---------------------------------------------------------------------------
# Gesamtberechnung
# ---------------------------------------------------------------------------

def berechne(inputs: dict, verlauf_jahre: int = 30) -> dict:
    kaufpreis = inputs["kaufpreis"]
    wohnflaeche = inputs["objekt"]["wohnflaeche_qm"]
    kaufjahr = inputs["objekt"]["kaufjahr"]
    betrachtungsjahr = inputs["prognose"]["betrachtungsjahr"]
    jahr_index_zukunft = max(betrachtungsjahr - kaufjahr, 0)

    darlehen_liste = [
        {"summe": d["summe"], "zins_pct": d["zins_pct"], "laufzeit_jahre": d["laufzeit_jahre"]}
        for d in inputs["darlehen"] if d.get("summe", 0) > 0
    ]
    darlehenssumme = sum(d["summe"] for d in darlehen_liste)

    kaufnebenkosten = berechne_kaufnebenkosten(kaufpreis, darlehenssumme, inputs["kaufnebenkosten_pct"])
    investitionen = berechne_investitionen(inputs.get("investitionen", []), kaufpreis)

    gesamtinvestitionskosten = kaufpreis + kaufnebenkosten["summe"] + investitionen["kosten_gesamt"]

    afa_basis_gebaeude = berechne_afa_basis_gebaeude(
        kaufpreis, kaufnebenkosten["summe_ohne_pfandrecht"], inputs["steuern"]["anteil_gebaeude_pct"]
    )
    afa_gebaeude_jahr = afa_basis_gebaeude * inputs["steuern"]["afa_satz_pct"] / 100
    afa_jahr_gesamt = afa_gebaeude_jahr + investitionen["afa_pro_jahr"]

    nettokaltmiete_monat = berechne_nettokaltmiete(
        inputs["miete"]["kaltmiete_monat"],
        inputs["miete"]["stellplatz_miete"], inputs["objekt"]["stellplaetze"],
        inputs["miete"]["sonstige_miete"],
    )

    max_jahre = max(verlauf_jahre, jahr_index_zukunft + 2)
    fin = berechne_finanzierung(darlehen_liste, max_jahre)

    basis = {
        "nettokaltmiete_monat": nettokaltmiete_monat,
        "betriebskosten_gesamt_monat": inputs["betriebskosten"]["betriebskosten_gesamt_monat"],
        "davon_reparaturruecklage_monat": inputs["betriebskosten"]["davon_reparaturruecklage_monat"],
        "sonstige_umlegbar_monat": inputs["betriebskosten"]["sonstige_umlegbar_monat"],
        "eigene_instandhaltung_monat": wohnflaeche * inputs["ruecklagen"]["eigene_instandhaltung_pro_qm_jahr"] / 12,
        "mietausfall_pct": inputs["ruecklagen"]["kalkulatorischer_mietausfall_pct"],
        "sonstige_nicht_umlegbar_monat": inputs["betriebskosten"]["sonstige_nicht_umlegbar_monat"],
        "afa_monat": afa_jahr_gesamt / 12,
        "grenzsteuersatz_pct": inputs["steuern"]["grenzsteuersatz_pct"],
    }

    jahre_ergebnisse = [
        simuliere_jahr(basis, inputs["prognose"], fin["verlauf"], i) for i in range(max_jahre)
    ]

    heute = jahre_ergebnisse[0]
    zukunft = jahre_ergebnisse[jahr_index_zukunft]

    wertsteigerung_pct = inputs["prognose"]["wertsteigerung_pct"] / 100
    wert_heute = investitionen["neuer_wert"]
    wert_zukunft = investitionen["neuer_wert"] * (1 + wertsteigerung_pct) ** (jahr_index_zukunft + 1)

    kumulierter_cashflow_zukunft = sum(j["cashflow_nach_steuern_jahr"] for j in jahre_ergebnisse[:jahr_index_zukunft + 1])

    eigenkapital = inputs["eigenkapital"]

    kennzahlen_heute = _kennzahlen_fuer_jahr(heute, kaufpreis, gesamtinvestitionskosten, eigenkapital,
                                              inputs["prognose"]["wertsteigerung_pct"])
    kennzahlen_zukunft = _kennzahlen_fuer_jahr(zukunft, kaufpreis, gesamtinvestitionskosten, eigenkapital,
                                                inputs["prognose"]["wertsteigerung_pct"])

    vermoegenszuwachs_zukunft = wert_zukunft - zukunft["restschuld_jahresende"] - eigenkapital + kumulierter_cashflow_zukunft
    beleihungsreserve_zukunft = wert_zukunft - zukunft["restschuld_jahresende"]
    kontostand_zukunft = -eigenkapital + kumulierter_cashflow_zukunft

    profi = {
        "wert_zukunft": round(wert_zukunft, 2),
        "restschuld_zukunft": zukunft["restschuld_jahresende"],
        "kumulierter_cashflow_zukunft": round(kumulierter_cashflow_zukunft, 2),
        "vermoegenszuwachs_zukunft": round(vermoegenszuwachs_zukunft, 2),
        "beleihungsreserve_zukunft": round(beleihungsreserve_zukunft, 2),
        "kontostand_zukunft": round(kontostand_zukunft, 2),
        "zinsaenderungsrisiko": zinsaenderungsrisiko(heute, fin, basis),
    }

    break_even = _break_even(jahre_ergebnisse, eigenkapital, kaufjahr)

    verlauf = _kennzahlen_verlauf(jahre_ergebnisse, investitionen["neuer_wert"], wertsteigerung_pct,
                                   eigenkapital, kaufjahr, verlauf_jahre)

    return {
        "kaufnebenkosten": kaufnebenkosten,
        "investitionen": investitionen,
        "gesamtinvestitionskosten": round(gesamtinvestitionskosten, 2),
        "afa_basis_gebaeude": round(afa_basis_gebaeude, 2),
        "afa_gebaeude_jahr": round(afa_gebaeude_jahr, 2),
        "afa_jahr_gesamt": round(afa_jahr_gesamt, 2),
        "nettokaltmiete_monat": nettokaltmiete_monat,
        "finanzierung": {
            "darlehenssumme": fin["darlehenssumme"],
            "zins_gewichtet_pct": fin["zins_gewichtet_pct"],
            "tilgung_gewichtet_pct": fin["tilgung_gewichtet_pct"],
            "laufzeit_gewichtet_jahre": fin["laufzeit_gewichtet_jahre"],
            "annuitaet_jahr": fin["annuitaet_jahr"],
            "annuitaet_monat": fin["annuitaet_monat"],
            "tranchen": fin["tranchen"],
            "eigenkapital": eigenkapital,
            "finanzierungsquote_pct": round(fin["darlehenssumme"] / kaufpreis * 100, 1) if kaufpreis else None,
        },
        "heute_monatlich": {
            "nettokaltmiete_monat": heute["nettokaltmiete_monat"],
            "bruttokaltmiete_monat": heute["bruttokaltmiete_monat"],
            "bewirtschaftungskosten_monat": heute["bewirtschaftungskosten_monat"],
        },
        "kennzahlen_heute": kennzahlen_heute,
        "kennzahlen_zukunft": kennzahlen_zukunft,
        "betrachtungsjahr": betrachtungsjahr,
        "jahre_nach_kauf": jahr_index_zukunft,
        "profi": profi,
        "break_even": break_even,
        "verlauf": verlauf,
        "wert_heute": round(wert_heute, 2),
    }


def _kennzahlen_fuer_jahr(jahr_ergebnis: dict, kaufpreis: float, gesamtinvestitionskosten: float,
                           eigenkapital: float, wertsteigerung_pct: float) -> dict:
    nettokaltmiete_jahr = jahr_ergebnis["nettokaltmiete_jahr"]
    bruttomietrendite = nettokaltmiete_jahr / kaufpreis * 100 if kaufpreis else None
    kaufpreisfaktor = kaufpreis / nettokaltmiete_jahr if nettokaltmiete_jahr else None

    # Nettomietrendite nutzt die tatsächlich nicht umlegbaren Kosten p.a.
    umlegbar_jahr = jahr_ergebnis["bruttokaltmiete_monat"] * 12 - nettokaltmiete_jahr
    nicht_umlegbar_jahr = jahr_ergebnis["bewirtschaftungskosten_monat"] * 12 - umlegbar_jahr
    nettomietrendite = (
        (nettokaltmiete_jahr - nicht_umlegbar_jahr) / gesamtinvestitionskosten * 100
        if gesamtinvestitionskosten else None
    )

    tilgung_jahr = jahr_ergebnis["tilgung_jahr"]
    cf_nach_steuern_jahr = jahr_ergebnis["cashflow_nach_steuern_jahr"]
    wertsteigerung_jahr = kaufpreis * wertsteigerung_pct / 100

    vermoegenszuwachs_ohne_wertsteigerung = cf_nach_steuern_jahr + tilgung_jahr
    vermoegenszuwachs_mit_wertsteigerung = vermoegenszuwachs_ohne_wertsteigerung + wertsteigerung_jahr

    ekr_ohne = vermoegenszuwachs_ohne_wertsteigerung / eigenkapital * 100 if eigenkapital else None
    ekr_mit = vermoegenszuwachs_mit_wertsteigerung / eigenkapital * 100 if eigenkapital else None

    return {
        "nettokaltmiete_jahr": round(nettokaltmiete_jahr, 2),
        "bruttomietrendite_pct": round(bruttomietrendite, 2) if bruttomietrendite is not None else None,
        "nettomietrendite_pct": round(nettomietrendite, 2) if nettomietrendite is not None else None,
        "kaufpreisfaktor": round(kaufpreisfaktor, 2) if kaufpreisfaktor is not None else None,
        "cashflow_operativ_monat": jahr_ergebnis["cashflow_operativ_monat"],
        "cashflow_nach_steuern_monat": jahr_ergebnis["cashflow_nach_steuern_monat"],
        "vermoegenszuwachs_ohne_wertsteigerung": round(vermoegenszuwachs_ohne_wertsteigerung, 2),
        "vermoegenszuwachs_mit_wertsteigerung": round(vermoegenszuwachs_mit_wertsteigerung, 2),
        "eigenkapitalrendite_ohne_wertsteigerung_pct": round(ekr_ohne, 2) if ekr_ohne is not None else None,
        "eigenkapitalrendite_mit_wertsteigerung_pct": round(ekr_mit, 2) if ekr_mit is not None else None,
    }


def zinsaenderungsrisiko(heute: dict, fin: dict, basis: dict) -> dict:
    """Zinssatz, bei dem der operative Cashflow (vor Steuern) auf 0 sinkt,
    bei gleichbleibendem Tilgungssatz. HINWEIS: In der Vorlage stand hier ein
    Wert (842 €/10,13%), der sich aus dem kopierten Text nicht widerspruchsfrei
    rekonstruieren ließ - das ist eine plausible Ersatzformel, keine
    bestätigte 1:1-Nachbildung."""
    darlehenssumme = fin["darlehenssumme"]
    if not darlehenssumme:
        return {"zinssatz_pct": None, "monatliche_zinsen": None}
    tilgung_pct = fin["tilgung_gewichtet_pct"]
    bruttokaltmiete_jahr = heute["bruttokaltmiete_monat"] * 12
    bewirtschaftung_jahr = heute["bewirtschaftungskosten_monat"] * 12
    verfuegbar_fuer_annuitaet = bruttokaltmiete_jahr - bewirtschaftung_jahr
    grenz_zinssatz_pct = verfuegbar_fuer_annuitaet / darlehenssumme * 100 - tilgung_pct
    grenz_zinsen_monat = darlehenssumme * grenz_zinssatz_pct / 100 / 12
    return {
        "zinssatz_pct": round(grenz_zinssatz_pct, 2),
        "monatliche_zinsen": round(grenz_zinsen_monat, 2),
    }


def _break_even(jahre_ergebnisse: list, eigenkapital: float, kaufjahr: int) -> dict:
    cf_positiv_jahr = None
    kumuliert = 0.0
    kum_positiv_jahr = None
    kum_positiv_vorher = 0.0
    kum_inkl_ek_positiv_jahr = None

    for j in jahre_ergebnisse:
        cf = j["cashflow_nach_steuern_jahr"]
        if cf_positiv_jahr is None and cf > 0:
            cf_positiv_jahr = kaufjahr + j["jahr_index"]

        vorher = kumuliert
        kumuliert += cf
        if kum_positiv_jahr is None and kumuliert > 0:
            kum_positiv_jahr = kaufjahr + j["jahr_index"]
            kum_positiv_vorher = round(vorher, 2)
        if kum_inkl_ek_positiv_jahr is None and (kumuliert - eigenkapital) > 0:
            kum_inkl_ek_positiv_jahr = kaufjahr + j["jahr_index"]

    return {
        "cashflow_nach_steuern_erstmals_positiv_jahr": cf_positiv_jahr,
        "kumulierter_cashflow_bis_dahin": kum_positiv_vorher,
        "kumulierter_cashflow_erstmals_positiv_jahr": kum_positiv_jahr,
        "kumulierter_cashflow_inkl_ek_erstmals_positiv_jahr": kum_inkl_ek_positiv_jahr,
    }


def _kennzahlen_verlauf(jahre_ergebnisse: list, neuer_wert: float, wertsteigerung_pct: float,
                         eigenkapital: float, kaufjahr: int, verlauf_jahre: int) -> list:
    zeilen = []
    kumuliert = 0.0
    for j in jahre_ergebnisse[:verlauf_jahre]:
        kumuliert += j["cashflow_nach_steuern_jahr"]
        wert = neuer_wert * (1 + wertsteigerung_pct) ** (j["jahr_index"] + 1)
        zeilen.append({
            "jahr": kaufjahr + j["jahr_index"],
            "nettokaltmiete_jahr": j["nettokaltmiete_jahr"],
            "cashflow_nach_steuern_jahr": j["cashflow_nach_steuern_jahr"],
            "kumulierter_cashflow": round(kumuliert, 2),
            "restschuld": j["restschuld_jahresende"],
            "wert_immobilie": round(wert, 2),
            "beleihungsreserve": round(wert - j["restschuld_jahresende"], 2),
            "kontostand": round(kumuliert - eigenkapital, 2),
        })
    return zeilen
