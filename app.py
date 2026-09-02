import io
import webbrowser
from threading import Timer

from flask import Flask, render_template, request, redirect, url_for, flash

import db
import pdf_extractor
from calculations import calculate

app = Flask(__name__)
app.secret_key = "immobilien-kalkulator-lokal"  # nur fuer Flash-Messages, kein Login

FIELD_LABELS = {
    "kaufpreis": "Kaufpreis / Verkehrswert (€)",
    "wohnflaeche": "Wohnfläche (m²)",
    "grundstuecksflaeche": "Grundstücksfläche (m²)",
    "baujahr": "Baujahr",
    "zimmer": "Anzahl Zimmer",
    "jahresnettokaltmiete": "Jahresnettokaltmiete (€)",
    "bewirtschaftungskosten": "Bewirtschaftungskosten p.a. (€)",
    "adresse": "Adresse / Lage",
    "anzahl_einheiten": "Anzahl Einheiten",
    "etage": "Geschoss / Etage",
    "restnutzungsdauer": "Restnutzungsdauer (Jahre)",
    "bodenrichtwert": "Bodenrichtwert (€/m²)",
    "baujahr_modernisierung": "Jahr Modernisierung/Sanierung",
    "liegenschaftszins_pct": "Liegenschaftszins (%)",
    "bewertungsverfahren": "Wertermittlungsverfahren",
}

FINANCING_DEFAULTS = {
    "grunderwerbsteuer_pct": 5.0,
    "notar_grundbuch_pct": 1.5,
    "makler_pct": 3.57,
    "eigenkapital": 0,
    "zinssatz_pct": 4.0,
    "tilgungssatz_pct": 2.0,
    "hausgeld_nicht_umlagefaehig_monat": 0,
    "instandhaltungsruecklage_qm_jahr": 10.0,
}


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

    financing = dict(FINANCING_DEFAULTS)
    grunderwerbsteuer_auto = extracted.get("grunderwerbsteuer_pct") is not None
    if grunderwerbsteuer_auto:
        financing["grunderwerbsteuer_pct"] = extracted["grunderwerbsteuer_pct"]

    return render_template(
        "review.html",
        dateiname=uploaded_file.filename,
        extracted=extracted,
        field_labels=FIELD_LABELS,
        financing=financing,
        grunderwerbsteuer_auto=grunderwerbsteuer_auto,
        text_found=bool(text.strip()),
    )


def _to_float(value):
    if value in (None, ""):
        return None
    return float(str(value).replace(",", "."))


@app.route("/calculate", methods=["POST"])
def do_calculate():
    form = request.form

    kaufpreis = _to_float(form.get("kaufpreis"))
    jahresnettokaltmiete = _to_float(form.get("jahresnettokaltmiete"))
    if not kaufpreis or not jahresnettokaltmiete:
        flash("Kaufpreis und Jahresnettokaltmiete werden für die Berechnung benötigt.")
        return redirect(url_for("index"))

    inputs = {
        "kaufpreis": kaufpreis,
        "wohnflaeche": _to_float(form.get("wohnflaeche")),
        "grundstuecksflaeche": _to_float(form.get("grundstuecksflaeche")),
        "baujahr": int(form["baujahr"]) if form.get("baujahr") else None,
        "zimmer": _to_float(form.get("zimmer")),
        "jahresnettokaltmiete": jahresnettokaltmiete,
        "bewirtschaftungskosten": _to_float(form.get("bewirtschaftungskosten")) or 0,
        "adresse": form.get("adresse") or None,
        "anzahl_einheiten": _to_float(form.get("anzahl_einheiten")),
        "etage": form.get("etage") or None,
        "restnutzungsdauer": _to_float(form.get("restnutzungsdauer")),
        "bodenrichtwert": _to_float(form.get("bodenrichtwert")),
        "baujahr_modernisierung": int(form["baujahr_modernisierung"]) if form.get("baujahr_modernisierung") else None,
        "liegenschaftszins_pct": _to_float(form.get("liegenschaftszins_pct")),
        "bewertungsverfahren": form.get("bewertungsverfahren") or None,
        "grunderwerbsteuer_pct": _to_float(form.get("grunderwerbsteuer_pct")) or 0,
        "notar_grundbuch_pct": _to_float(form.get("notar_grundbuch_pct")) or 0,
        "makler_pct": _to_float(form.get("makler_pct")) or 0,
        "eigenkapital": _to_float(form.get("eigenkapital")) or 0,
        "zinssatz_pct": _to_float(form.get("zinssatz_pct")) or 0,
        "tilgungssatz_pct": _to_float(form.get("tilgungssatz_pct")) or 0,
        "hausgeld_nicht_umlagefaehig_monat": _to_float(form.get("hausgeld_nicht_umlagefaehig_monat")) or 0,
        "instandhaltungsruecklage_qm_jahr": _to_float(form.get("instandhaltungsruecklage_qm_jahr")) or 0,
    }

    ergebnisse = calculate(inputs)

    name = form.get("name") or inputs.get("adresse") or "Objekt ohne Namen"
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
    return render_template(
        "result.html",
        objekt=objekt,
        field_labels=FIELD_LABELS,
    )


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
