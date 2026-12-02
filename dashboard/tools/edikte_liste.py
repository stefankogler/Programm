#!/usr/bin/env python3
"""Holt Wiener Zwangsversteigerungen aus der Ediktsdatei und filtert Wohnungen.

Aufruf (Beispiele):
  python3 dashboard/tools/edikte_liste.py --out /tmp/edikte
  python3 dashboard/tools/edikte_liste.py --out /tmp/edikte --max-gebot 200000 --download

Ergebnis in --out:
  liste_alle.json    alle Wiener Einträge der Liste (Termin, Adresse, Objekt, Edikt-ID)
  kandidaten.json    Wohnungen mit Termin in der Zukunft und geringstem Gebot <= Grenze
  edikte/<id>.html   Edikt-Seiten der Kandidaten
  pdf/, txt/         mit --download: Gutachten-PDFs und pdftotext-Ausgabe

Voraussetzung: curl, pdftotext (poppler-utils), Netzzugang zu edikte.justiz.gv.at.
Die Ediktsseite ist öffentlich. Wartezeit zwischen Abrufen, um den Server zu schonen.
"""
import argparse, html, json, os, re, subprocess, sys, time

BASE = "https://edikte.justiz.gv.at"
LIST_URL = (BASE + "/edikte/ex/exedi3.nsf/suchedi?SearchView&subf=eex&SearchOrder=4&SearchMax=4999"
            "&retfields=~BL=0&ftquery=&query=%28%5BBL%5D%3D%280%29%29")   # BL=0 = Wien, alle Kategorien
UA = "Mozilla/5.0"
NEGATIV = re.compile(r"Stellplatz|KFZ|Garage|Lager|Büro|Geschäft|Lokal|Tankstelle|Rohdach|Zinshaus|Mietshaus|"
                     r"Mehrfamilienhaus|Einfamilienhaus|Zweifamilienhaus|Reihenhaus|bebaubar|Baurecht|Hausanteil|"
                     r"Miteigentumsanteile|Ordination|Magazin|Wertermittlung", re.I)
POSITIV = re.compile(r"Wohnung|Whg", re.I)               # sicher eine Wohnung
UNSICHER = re.compile(r"Wohnungseigentum", re.I)          # kann auch Büro/Lokal sein, prüfen


def curl(url, out=None):
    cmd = ["curl", "-fsS", "-m", "120", "-A", UA, url]
    if out:
        cmd += ["-o", out]
    r = subprocess.run(cmd, capture_output=True)
    if r.returncode != 0:
        raise RuntimeError("curl %s: %s" % (url[:90], r.stderr.decode("utf8", "ignore")[:200]))
    return r.stdout


def text_of(raw):
    s = raw.decode("utf-8", "ignore")
    s = re.sub(r"<script.*?</script>|<style.*?</style>", "", s, flags=re.S)
    s = re.sub(r"<[^>]+>", "\n", s)
    s = html.unescape(s)
    return [l.strip() for l in s.split("\n") if l.strip()]


def parse_list(raw):
    s = raw.decode("utf-8", "ignore")
    rows = []
    for r in re.findall(r"<tr[^>]*>(.*?)</tr>", s, re.S | re.I):
        cells = re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", r, re.S | re.I)
        links = re.findall(r'href="([^"]+)"', r)
        t = [re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", c))).strip() for c in cells]
        if len(t) >= 4 and links:
            rows.append({"termin": t[1], "adr": t[2], "obj": t[3],
                         "id": links[0].split("/")[-1].replace("!OpenDocument", "")})
    return rows


def eur(txt):
    m = re.search(r"([\d.]+),(\d\d)\s*EUR", txt or "")
    return float(m.group(1).replace(".", "") + "." + m.group(2)) if m else None


def parse_detail(raw):
    ls = text_of(raw)
    d = {}
    lab = {"Aktenzeichen:": "az", "Dienststelle:": "gericht", "Schätzwert:": "schaetzwert",
           "Geringstes Gebot:": "geringstes_gebot", "Vadium:": "vadium", "Versteigerungstermin:": "termin_detail",
           "Neuer Tagsatzungstermin:": "neuer_termin_detail", "Zubehör:": "zubehoer"}
    for i, l in enumerate(ls):
        if l in lab and i + 1 < len(ls):
            d.setdefault(lab[l], ls[i + 1])
        if l == "Besichtigungszeit:" and i + 1 < len(ls):
            d.setdefault("besichtigung", " | ".join(ls[i + 1:i + 4])[:400])
    for k in ("schaetzwert", "geringstes_gebot", "vadium"):
        d[k + "_eur"] = eur(d.get(k))
    return d


def pdf_links(raw):
    return sorted(set(re.findall(r'href="([^"]+\$file/[^"]+\.pdf)"', raw.decode("utf-8", "ignore"), re.I)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--max-gebot", type=float, default=200000, help="Grenze fürs geringste Gebot")
    ap.add_argument("--toleranz", type=float, default=0.05, help="Toleranz, 0.05 = bis 5 %% drüber als 'knapp'")
    ap.add_argument("--download", action="store_true", help="Gutachten-PDFs laden und in Text umwandeln")
    a = ap.parse_args()
    for sub in ("edikte", "pdf", "txt"):
        os.makedirs(os.path.join(a.out, sub), exist_ok=True)

    alle = parse_list(curl(LIST_URL))
    json.dump(alle, open(os.path.join(a.out, "liste_alle.json"), "w"), ensure_ascii=False, indent=1)
    print("Einträge Wien:", len(alle))

    kand = []
    for e in alle:
        if not re.match(r"(Versteigerung|Verschiebung)", e["termin"]):
            continue
        txt = e["adr"] + " " + e["obj"]
        sicher = bool(POSITIV.search(e["obj"]) or re.search(r"Eigentumswohnung", e["adr"]))
        if not (sicher or UNSICHER.search(txt)) or NEGATIV.search(e["obj"]):
            continue
        raw = curl("%s/edikte/ex/exedi3.nsf/alldoc/%s!OpenDocument" % (BASE, e["id"]))
        open(os.path.join(a.out, "edikte", e["id"] + ".html"), "wb").write(raw)
        d = parse_detail(raw)
        e.update(d)
        e["pdfs"] = pdf_links(raw)
        e["art_unsicher"] = not sicher   # nur 'Wohnungseigentumsobjekt': im Gutachten prüfen, ob Wohnung
        gg = e.get("geringstes_gebot_eur")
        if gg is not None and gg > a.max_gebot * (1 + a.toleranz):
            continue
        e["knapp_ueber_budget"] = bool(gg and gg > a.max_gebot)
        kand.append(e)
        time.sleep(0.5)

    if a.download:
        for e in kand:
            for i, p in enumerate(e["pdfs"]):
                name = os.path.join(a.out, "pdf", "%s_%d.pdf" % (e["id"], i))
                if not os.path.exists(name):
                    curl(BASE + p if p.startswith("/") else p, name)
                subprocess.run(["pdftotext", "-layout", name, os.path.join(a.out, "txt", "%s_%d.txt" % (e["id"], i))])
                time.sleep(0.5)

    json.dump(kand, open(os.path.join(a.out, "kandidaten.json"), "w"), ensure_ascii=False, indent=1)
    print("Kandidaten (Wohnung, Termin offen, geringstes Gebot <= %.0f € +%d %%): %d" %
          (a.max_gebot, a.toleranz * 100, len(kand)))
    for e in kand:
        print(" ", e["termin"][:34].ljust(34), e["adr"][:58].ljust(58), e["obj"][:26], "| GG", e.get("geringstes_gebot_eur"), "| PRÜFEN: Art" if e["art_unsicher"] else "")


if __name__ == "__main__":
    sys.exit(main())
