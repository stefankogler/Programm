import io
import webbrowser
from threading import Timer

from flask import Flask, render_template, request, redirect, url_for, flash

import airbnb
import calculations
import charts
import db
import pdf_extractor

app = Flask(__name__)
app.secret_key = "immobilien-kalkulator-lokal"  # nur fuer Flash-Messages, kein Login


def eur_filter(value, decimals=0):
    if value is None:
        return "–"
    formatted = f"{value:,.{decimals}f}"
    integer, _, frac = formatted.partition(".")
    integer = integer.replace(",", ".")
    return integer if decimals == 0 else f"{integer},{frac}"


app.jinja_env.filters["eur"] = eur_filter

DEFAULTS = {
    "nk_makler_pct": calculations.MAKLER_PCT_DEFAULT,
    "nk_notar_pct": calculations.NOTAR_PCT_DEFAULT,
    "nk_grundbuch_pct": calculations.GRUNDBUCH_PCT_DEFAULT,
    "nk_grunderwerbsteuer_pct": calculations.GRUNDERWERBSTEUER_PCT_DEFAULT,
    "nk_sonstige_pct": 0.0,
    "nk_pfandrecht_pct": calculations.PFANDRECHT_PCT_DEFAULT,
    "steuern_afa_satz_pct": calculations.AFA_SATZ_PCT_DEFAULT,
    "steuern_anteil_gebaeude_pct": calculations.ANTEIL_GEBAEUDE_PCT_DEFAULT,
    "steuern_grenzsteuersatz_pct": 0.0,
    "ruecklagen_mietausfall_pct": calculations.MIETAUSFALL_PCT_DEFAULT,
    "ruecklagen_eigene_instandhaltung_pro_qm_jahr": calculations.EIGENE_INSTANDHALTUNG_PRO_QM_JAHR_DEFAULT,
    "prognose_kostensteigerung_pct": calculations.KOSTENSTEIGERUNG_PCT_DEFAULT,
    "prognose_mietsteigerung_pct": calculations.MIETSTEIGERUNG_PCT_DEFAULT,
    "prognose_wertsteigerung_pct": calculations.WERTSTEIGERUNG_PCT_DEFAULT,
    "darlehen_laufzeit_jahre": calculations.LAUFZEIT_JAHRE_DEFAULT,
    "sanierungskosten_jahre": calculations.SANIERUNG_AFA_JAHRE_DEFAULT,
}


def _float(form, key, default=0.0):
    val = form.get(key)
    if val in (None, ""):
        return default
    try:
        return float(str(val).replace(",", "."))
    except ValueError:
        return default


def _int(form, key, default=0):
    val = form.get(key)
    if val in (None, ""):
        return default
    try:
        return int(float(str(val).replace(",", ".")))
    except ValueError:
        return default


def form_to_inputs(form) -> dict:
    kaufjahr = _int(form, "objekt_kaufjahr", 2026)

    investitionen = []
    for i in range(1, 5):
        kosten = _float(form, f"inv{i}_kosten", 0)
        if kosten <= 0:
            continue
        investitionen.append({
            "name": form.get(f"inv{i}_name") or f"Investition {i}",
            "kosten": kosten,
            "steuerlich": form.get(f"inv{i}_steuerlich", "ignorieren"),
            "jahre": _int(form, f"inv{i}_jahre", 1),
            "wertsteigernd": form.get(f"inv{i}_wertsteigernd") == "on",
        })

    sonst_umlegbar_summe = 0.0
    for i in range(1, 5):
        sonst_umlegbar_summe += _float(form, f"sonst_uml{i}_betrag", 0)

    sonst_nicht_umlegbar_summe = 0.0
    for i in range(1, 5):
        sonst_nicht_umlegbar_summe += _float(form, f"sonst_nichtuml{i}_betrag", 0)

    darlehen = []
    for i in range(1, 5):
        summe = _float(form, f"darlehen{i}_summe", 0)
        darlehen.append({
            "summe": summe,
            "zins_pct": _float(form, f"darlehen{i}_zins_pct", 0),
            "laufzeit_jahre": _int(form, f"darlehen{i}_laufzeit_jahre", calculations.LAUFZEIT_JAHRE_DEFAULT),
        })

    sanierungskosten = _float(form, "sanierungskosten", 0)
    if sanierungskosten > 0:
        investitionen.append({
            "name": "Sanierungskosten",
            "kosten": sanierungskosten,
            "steuerlich": "jahre",
            "jahre": _int(form, "sanierungskosten_jahre", calculations.SANIERUNG_AFA_JAHRE_DEFAULT),
            "wertsteigernd": False,
        })

    inputs = {
        "objekt": {
            "adresse": form.get("objekt_adresse") or None,
            "kaufdatum": form.get("objekt_kaufdatum") or None,
            "kaufjahr": kaufjahr,
            "kuerzel": form.get("objekt_kuerzel") or None,
            "wohnflaeche_qm": _float(form, "objekt_wohnflaeche_qm", 0),
            "stellplaetze": _int(form, "objekt_stellplaetze", 0),
        },
        "kaufpreis": _float(form, "kaufpreis", 0),
        "kaufnebenkosten_pct": {
            "makler": _float(form, "nk_makler_pct", 0),
            "notar": _float(form, "nk_notar_pct", 0),
            "grundbuch": _float(form, "nk_grundbuch_pct", 0),
            "grunderwerbsteuer": _float(form, "nk_grunderwerbsteuer_pct", 0),
            "sonstige": _float(form, "nk_sonstige_pct", 0),
            "pfandrecht": _float(form, "nk_pfandrecht_pct", 0),
        },
        "investitionen": investitionen,
        "miete": {
            "kaltmiete_monat": _float(form, "miete_kaltmiete_monat", 0),
            "stellplatz_miete": _float(form, "miete_stellplatz_miete", 0),
            "sonstige_miete": _float(form, "miete_sonstige_miete", 0),
        },
        "steuern": {
            "afa_satz_pct": _float(form, "steuern_afa_satz_pct", 0),
            "anteil_gebaeude_pct": _float(form, "steuern_anteil_gebaeude_pct", 0),
            "grenzsteuersatz_pct": _float(form, "steuern_grenzsteuersatz_pct", 0),
        },
        "ruecklagen": {
            "kalkulatorischer_mietausfall_pct": _float(form, "ruecklagen_mietausfall_pct", 0),
            "eigene_instandhaltung_pro_qm_jahr": _float(form, "ruecklagen_eigene_instandhaltung_pro_qm_jahr", 0),
        },
        "betriebskosten": {
            "betriebskosten_gesamt_monat": _float(form, "bk_betriebskosten_gesamt_monat", 0),
            "davon_reparaturruecklage_monat": _float(form, "bk_reparaturruecklage_monat", 0),
            "sonstige_umlegbar_monat": sonst_umlegbar_summe,
            "sonstige_nicht_umlegbar_monat": sonst_nicht_umlegbar_summe,
        },
        "darlehen": darlehen,
        "eigenkapital": _float(form, "eigenkapital", 0),
        "prognose": {
            "kostensteigerung_pct": _float(form, "prognose_kostensteigerung_pct", 0),
            "mietsteigerung_pct": _float(form, "prognose_mietsteigerung_pct", 0),
            "wertsteigerung_pct": _float(form, "prognose_wertsteigerung_pct", 0),
            "betrachtungsjahr": _int(form, "prognose_betrachtungsjahr", kaufjahr + 3),
        },
    }

    if form.get("airbnb_aktiv") == "on":
        sperrtage = [_float(form, f"airbnb_sperrtage_{i}", 0) for i in range(1, 13)]
        auslastung = [_float(form, f"airbnb_auslastung_{i}", 0) for i in range(1, 13)]
        nachtpreis = [_float(form, f"airbnb_nachtpreis_{i}", 0) for i in range(1, 13)]
        fixkosten_monat = (
            _float(form, "airbnb_strom_monat", 0)
            + _float(form, "airbnb_internet_monat", 0)
            + inputs["betriebskosten"]["betriebskosten_gesamt_monat"]
            + _float(form, "airbnb_versicherung_monat", 0)
            + _float(form, "airbnb_software_monat", 0)
            + inputs["objekt"]["wohnflaeche_qm"] * inputs["ruecklagen"]["eigene_instandhaltung_pro_qm_jahr"] / 12
            + _float(form, "airbnb_sonstige_monat", 0)
        )
        inputs["airbnb"] = {
            "aktiv": True,
            "sperrtage": sperrtage,
            "auslastung_pct": auslastung,
            "nachtpreis": nachtpreis,
            "aufenthaltsdauer_naechte": _float(form, "airbnb_aufenthaltsdauer_naechte", 3),
            "reinigungspauschale_erloes": _float(form, "airbnb_reinigungspauschale_erloes", 0),
            "ortstaxe_pro_nacht_person": _float(form, "airbnb_ortstaxe_pro_nacht_person", 0),
            "personen_pro_buchung": _float(form, "airbnb_personen_pro_buchung", 2),
            "plattformgebuehr_pct": _float(form, "airbnb_plattformgebuehr_pct", 0),
            "reinigungskosten_je_wechsel": _float(form, "airbnb_reinigungskosten_je_wechsel", 0),
            "waesche_je_buchung": _float(form, "airbnb_waesche_je_buchung", 0),
            "verwaltung_pct": _float(form, "airbnb_verwaltung_pct", 0),
            "fixkosten_monat": round(fixkosten_monat, 2),
        }
    else:
        inputs["airbnb"] = {"aktiv": False}

    return inputs


@app.route("/")
def index():
    return render_template("upload.html")


@app.route("/upload", methods=["POST"])
def upload():
    uploaded_file = request.files.get("pdf")
    if not uploaded_file or uploaded_file.filename == "":
        flash("Bitte ein PDF-Gutachten auswählen.")
        return redirect(url_for("index"))
    if not uploaded_file.filename.lower().endswith(".pdf"):
        flash("Es werden nur PDF-Dateien unterstützt.")
        return redirect(url_for("index"))

    try:
        text = pdf_extractor.extract_text(io.BytesIO(uploaded_file.read()))
        extracted = pdf_extractor.extract_fields(text)
    except Exception as exc:
        flash(f"PDF konnte nicht gelesen werden: {exc}")
        return redirect(url_for("index"))

    kaltmiete_monat = None
    if extracted.get("jahresnettokaltmiete"):
        kaltmiete_monat = round(extracted["jahresnettokaltmiete"] / 12, 2)

    betriebskosten_monat = extracted.get("betriebskosten_monat")
    betriebskosten_erkannt = betriebskosten_monat is not None
    if betriebskosten_monat is None and extracted.get("bewirtschaftungskosten"):
        betriebskosten_monat = round(extracted["bewirtschaftungskosten"] / 12, 2)

    return render_template(
        "review.html",
        dateiname=uploaded_file.filename,
        extracted=extracted,
        kaltmiete_monat=kaltmiete_monat,
        betriebskosten_monat=betriebskosten_monat,
        betriebskosten_erkannt=betriebskosten_erkannt,
        defaults=DEFAULTS,
        text_found=bool(text.strip()),
        airbnb_monate=list(zip(airbnb.MONATE, airbnb.abgeleitete_auslastung_wien())),
    )


@app.route("/berechnen", methods=["POST"])
def berechnen():
    form = request.form
    inputs = form_to_inputs(form)

    if not inputs["kaufpreis"] or not inputs["objekt"]["wohnflaeche_qm"]:
        flash("Kaufpreis und Wohnfläche werden für die Berechnung benötigt.")
        return redirect(url_for("index"))

    ergebnisse = calculations.berechne(inputs)

    if inputs["airbnb"]["aktiv"]:
        airbnb_ergebnis = airbnb.berechne_jahr(inputs["airbnb"])
        vergleich = airbnb.vergleich_langzeit_kurzzeit(
            ergebnisse["heute_monatlich"]["nettokaltmiete_monat"],
            ergebnisse["heute_monatlich"]["bewirtschaftungskosten_monat"],
            airbnb_ergebnis,
            ergebnisse["gesamtinvestitionskosten"],
        )
        steuer_hinweis = airbnb.steuerliche_hinweise(airbnb_ergebnis["gesamterloes_jahr"])
        ergebnisse["airbnb"] = {
            "jahr": airbnb_ergebnis,
            "vergleich": vergleich,
            "steuerhinweis": steuer_hinweis,
        }

    name = form.get("name") or inputs["objekt"]["adresse"] or "Objekt ohne Namen"
    dateiname = form.get("dateiname") or ""
    objekt_id = db.save_objekt(name, dateiname, inputs, ergebnisse)

    return redirect(url_for("view_objekt", objekt_id=objekt_id))


@app.route("/objekte")
def list_objekte():
    objekte = db.list_objekte()
    return render_template("list.html", objekte=objekte)


@app.route("/objekte/<int:objekt_id>")
def view_objekt(objekt_id):
    objekt = db.get_objekt(objekt_id)
    if not objekt:
        flash("Objekt nicht gefunden.")
        return redirect(url_for("list_objekte"))
    return render_template("result.html", objekt=objekt)


@app.route("/objekte/<int:objekt_id>/verlauf")
def objekt_verlauf(objekt_id):
    objekt = db.get_objekt(objekt_id)
    if not objekt:
        flash("Objekt nicht gefunden.")
        return redirect(url_for("list_objekte"))

    verlauf = objekt["ergebnisse"]["verlauf"]
    wert_chart = charts.linien_chart([
        {"label": "Wert der Immobilie", "farbe": "#1f7a5c",
         "werte": [(z["jahr"], z["wert_immobilie"]) for z in verlauf]},
        {"label": "Restschuld", "farbe": "#c0392b",
         "werte": [(z["jahr"], z["restschuld"]) for z in verlauf]},
    ])
    cashflow_chart = charts.linien_chart([
        {"label": "Kumulierter Cashflow", "farbe": "#1f7a5c",
         "werte": [(z["jahr"], z["kumulierter_cashflow"]) for z in verlauf]},
        {"label": "Kontostand (inkl. Eigenkapital)", "farbe": "#3a6ea5",
         "werte": [(z["jahr"], z["kontostand"]) for z in verlauf]},
    ])
    return render_template(
        "verlauf.html", objekt=objekt, verlauf=verlauf,
        wert_chart=wert_chart, cashflow_chart=cashflow_chart,
    )


@app.route("/objekte/<int:objekt_id>/bankgespraech")
def objekt_bankgespraech(objekt_id):
    objekt = db.get_objekt(objekt_id)
    if not objekt:
        flash("Objekt nicht gefunden.")
        return redirect(url_for("list_objekte"))
    return render_template("bankgespraech.html", objekt=objekt)


@app.route("/objekte/<int:objekt_id>/sanierung")
def objekt_sanierung(objekt_id):
    objekt = db.get_objekt(objekt_id)
    if not objekt:
        flash("Objekt nicht gefunden.")
        return redirect(url_for("list_objekte"))
    return render_template("sanierung.html", objekt=objekt)


@app.route("/objekte/<int:objekt_id>/airbnb")
def objekt_airbnb(objekt_id):
    objekt = db.get_objekt(objekt_id)
    if not objekt:
        flash("Objekt nicht gefunden.")
        return redirect(url_for("list_objekte"))
    if not objekt["inputs"].get("airbnb", {}).get("aktiv"):
        flash("Für dieses Objekt wurde keine Kurzzeitvermietung erfasst.")
        return redirect(url_for("view_objekt", objekt_id=objekt_id))
    return render_template("airbnb.html", objekt=objekt)


@app.route("/vergleich")
def vergleich():
    ids_param = request.args.get("ids", "")
    ids = [int(i) for i in ids_param.split(",") if i.strip().isdigit()]
    alle = db.list_objekte()
    if ids:
        ausgewaehlt = [o for o in alle if o["id"] in ids]
    else:
        ausgewaehlt = alle[:4]
    return render_template("vergleich.html", objekte=alle, ausgewaehlt=ausgewaehlt)


@app.route("/objekte/<int:objekt_id>/loeschen", methods=["POST"])
def delete_objekt(objekt_id):
    db.delete_objekt(objekt_id)
    flash("Objekt gelöscht.")
    return redirect(url_for("list_objekte"))


def _open_browser():
    webbrowser.open("http://127.0.0.1:5000")


if __name__ == "__main__":
    db.init_db()
    Timer(1.0, _open_browser).start()
    app.run(host="127.0.0.1", port=5000, debug=False)
