# Prüfbericht Bautechnik / BIM-Konsistenz (Entwurfsstand 2026-11-29)

Geprüft wurden die **Planungsdaten im Repository** (`entwurf_final/raumliste.json`, `wandtypen.md`, `aufbauten/`, `tragwerk/`, `elektro/`, `ifc/`, `schnitte_ansichten/`). Das Archicad-Modell selbst war nicht einsehbar; dafür liegt `pruefung/vergleich_archicad_vs_raumliste.py` bereit (siehe Abschnitt D). Alle bauphysikalischen und baurechtlichen Werte sind Entwurfsannahmen; Normwerte wurden nicht am Normtext verifiziert und stehen als „zu prüfen“. Das ersetzt keine Prüfung durch Planverfasser, Statiker, Bauphysiker und Brandschutzplaner.

Gewichtung: **K** = kritisch (vor dem Aufbau/der Einreichung lösen), **W** = wichtig, **P** = prüfen.

## A. Datenkonsistenz (BIM „vorne und hinten“)
| # | Befund | Gewicht |
|---|---|---|
| A1 | `ifc/`, `tragwerk/`, `elektro/`, `schnitte_ansichten/`, die Türpläne und `geruest.json` stammen vom **alten Grundriss** (Dateien 15:09–15:15), `entwurf_final/` vom 18:06. Das Tragwerk spricht noch von Ankleide, x = 6,5 und alter Kernanordnung. Diese Gewerke passen **nicht** zum gewählten Entwurf. | K |
| A2 | Der Vergleich des alten IFC mit der Raumliste zeigt es: EG Wände 20/24, Türen 14/22, Fenster 26/19, Räume 17/22; analog OG1 und PH (Skript `vergleich_archicad_vs_raumliste.py`). | K |
| A3 | Archicad muss **ausschließlich aus `entwurf_final/raumliste.json`** aufgebaut werden. Tragwerk, Elektro, Schnitte, Türen und IFC müssen danach daraus neu erzeugt werden (die entsprechenden Bots wurden gestoppt). | K |
| A4 | Aufbauten (`aufbauten.json`) und `wandtypen.md` sind konsistent (U-Werte unabhängig nachgerechnet: AW 0,212, WTW 0,578, STW 0,316, GD 0,365, FD 0,178, TD 0,154, BP 0,155 W/m²K, Rsi/Rse nach EN ISO 6946). `raumliste.json` führt die Wandtypen AW 38, WTW/KW 25, TIW 20, NIW 11,5 wie `wandtypen.md`. | ok |
| A5 | Geometrie: BGF 956,8 m², GFZ 0,478; tragende Achsen x = 11/15, y = 6,5 durchlaufend; EG und OG1 identisch aufgebaut. | ok |

## B. Bauphysik und Details
| # | Befund | Folge / Empfehlung | Gewicht |
|---|---|---|---|
| B1 | **Lichte Raumhöhe 2,51 m** (3,00 − 0,28 Decke − 0,20 Fußboden − 0,01 Putz), keine Reserve. Installationen, Lüftungsleitungen oder Abhängungen unterschreiten 2,50 m. | Geschosshöhe auf 3,10 m (Gebäudehöhe ≈ 9,45 m, GFZ unverändert) oder Fußbodenaufbau auf ≈ 17 cm; Mindestraumhöhe nach K-BV/OIB-RL 3 klären. | K |
| B2 | **Terrassenanschluss Penthouse:** Belag liegt ca. 4 cm über OKFF. Abdichtungsanschluss braucht ≥ 15 cm über Belag; barrierefreie Schwelle ≤ 2 cm. | Deckenversprung (Rohdecke Terrasse ≈ 15–20 cm tiefer) im Tragwerk vorsehen oder Entwässerungsrinne/Schwellenlösung; sonst Feuchte- und Wärmebrückenrisiko. | K |
| B3 | **Auskragende Balkone OG1** (2,2 m tief, je 11 m breit): Stahlbeton-Kragplatte durchdringt die Dämmebene. | Thermisch getrennte Anschlüsse (Isokorb o. ä.), ψ-Wert im Energieausweis; Kragplatte und Gegengewicht im Tragwerk nachweisen (im alten Tragwerk nicht enthalten). | K |
| B4 | **Schallschutz Kern:** Der Lift grenzt an das Elternzimmer (Whg 2 und 4) und im Penthouse an Kind 2. Technik und Schacht grenzen an Elternzimmer und Bad Eltern (Whg 1 und 3). | Anforderung an haustechnische Anlagen/Aufzug in Schlafräumen nach OIB-RL 5 prüfen; Aufzug körperschallentkoppeln, Vorsatzschalen, Technik/Lift nicht neben Schlafräume legen. | K |
| B5 | **Technik nur 11 m²:** Wärmeerzeuger, Hausanschluss, Verteiler, Müllraum, Kinderwagen-/Fahrradraum und Kellerabteile sind nicht untergebracht. Fußbodenheizung ist vorausgesetzt, ein Heizkonzept fehlt. | Keller oder Nebengebäude klären; Heizsystem (Wärmepumpe, Fernwärme o. ä.) festlegen. | K |
| B6 | **Fenster:** Uw, g-Wert, Einbaulage (in der Dämmebene), Sonnenschutz, Absturzsicherung der Fenstertüren (Brüstung/VSG) sind nicht festgelegt. Eckverglasung und raumhohe Verglasung nach Süden. | Sommerlichen Wärmeschutz (ÖNORM B 8110-3) nachweisen; Fensterprofil und Laibungsdetail definieren. | W |
| B7 | **Dachrand/Attika:** Anschlusshöhe ≥ 15 cm über Substrat, gedämmte Attika, Notüberläufe, Absturzsicherung, PV-Aufständerung (Auflast gegen Gründach). Liftschachtkopf ragt ca. 0,6–1,0 m über das Dach. | Detail Attika, Lift-Überfahrt und Dachdurchdringungen zeichnen; Glaser-/EN-15026-Nachweis für Warmdach „zu prüfen“. | W |
| B8 | **Sockel/Gründung:** Perimeterdämmung bis ≥ 30 cm unter Gelände, Sockelabdichtung ≥ 30 cm über Gelände (Mineralwolle am Sockel ungeeignet); Frostschürze ca. 1,0–1,2 m (Annahme); weiße Wanne mit Liftgrube ca. 1,5 m. | Baugrundgutachten (Grundwasser/Hochwasser im Glantal, Radon). | W |
| B9 | **Wohnungstrennwände und -decken:** nur einseitige 5-cm-Vorsatzschale; Flankenübertragung über durchlaufende Decken und Außenwände, Trittschall mit Fußbodenheizung. | Schallschutznachweis (DnT,w, L'nT,w) nach OIB-RL 5; Aufbau der Schalen/Entkopplung festlegen. | W |
| B10 | **Brandschutz:** Gebäudeklasse nach OIB-RL 2 prüfen (3 oberirdische Geschosse, Fluchtniveau ca. 6 m, vermutlich nicht GK 4); Stiegenhaus als einziger Fluchtweg, Türklassen, Schachtabschottungen, Fassade (Mineralwolle A1 ist günstig). | Brandschutzkonzept. | W |
| B11 | **Gebäudehöhe und Abstände:** ca. 9,15 m (mit Attika ca. 9,65 m) gegen Bebauungsplan und Abstandsregel St. Veit; 5 m Abstand ist nur Annahme. | Bauamt/Bebauungsplan. | W |
| B12 | **Barrierefreiheit:** Lift-Kabine 1,1 × 1,4 m in Schacht 2,0 × 2,5 m (Achsmaße) knapp; Türen 0,9 m, Bad 0,8 m; Schwellen EG-Terrasse und Haustür. | Lieferantendaten abwarten, Schwellenfreiheit im Detail. | P |

## C. Was passt
- U-Werte aller Aufbauten (Rechenweg nachvollzogen), Dachaufbau 0,178 gegenüber Richtwert 0,20, Außenwand 0,21.
- Tragachsen laufen durch alle Geschosse, keine Abfangungen im Entwurf.
- Räume erreichbar ohne Durchgangszimmer, Aufenthaltsräume mit Außenfenster (automatische Prüfung in `entwurf_final/pruefung.md`).

## D. Prüfung des Archicad-Modells
Sobald Archicad ein Geschoss fertig hat: IFC aus Archicad exportieren und `python pruefung/vergleich_archicad_vs_raumliste.py <export.ifc>` laufen lassen. Es meldet je Geschoss Abweichungen bei Wänden, Türen, Fenstern und Räumen gegen die Raumliste. Zusätzlich in Archicad prüfen: Bauteilbezeichnungen, Verbundbauteile (aus `aufbauten/archicad_aufbauten.json`), Geschosshöhen, Zonenflächen gegen `entwurf_final/BESCHREIBUNG.md`.

## E. Reihenfolge der Behebung
1. B1, B2, B3, B4, B5 entscheiden (Grundriss/Schnitt ändern).
2. Raumliste entsprechend anpassen und `gen_final.py` laufen lassen.
3. Tragwerk, Elektro, Schnitte, Türen, IFC aus der neuen Raumliste erzeugen (A1–A3).
4. Archicad aufbauen und mit dem Vergleichsskript prüfen.

---

# Nachprüfung Stand v3 (2026-11-29/30)

Grundlage: `entwurf_final/raumliste.json` v3. Tragwerk, Elektro, Schnitte/Ansichten, Aufbauten/Details, IFC und Archicad-Bauplan wurden daraus neu erzeugt (Erzeugungszeiten 22:14–22:28, einheitlicher Stand). Veraltete Unterlagen (alter Grundriss, `gen2.py`, `geruest.json`, alte Türpläne, Lageplan v1/v2) liegen in `archiv_alt_v0/`, ältere Entwürfe in `entwurf_A/`, `entwurf_B/`, `entwurf_final/v1/`, `v2/`.

## Datenkonsistenz
| Prüfung | Ergebnis |
|---|---|
| IFC gegen Raumliste (`vergleich_archicad_vs_raumliste.py`) | ALLES STIMMT: Wände 28/28/23, Türen 26/25/18, Fenster 21/21/18, Räume 26/26/19 |
| IFC-Validierung (ifcopenshell, EXPRESS) | 0 Meldungen |
| Höhensystem (OKFF 0 / 3,10 / 6,20, lichte Höhe 2,61, Bodenplatte OK −0,16) | in Raumliste, Schnitten, IFC, Aufbauten und Tragwerk gleich |
| Wandtypen (AW 38, WTW/KW 25, TIW 20, NIW 11,5) | einheitlich; `wandtypen.md/json` an die tatsächlichen Achsen x = 5,5/20,5, y = 6,5 angepasst |
| Bodenplatte EG | Fußboden liegt jetzt über der Platte (OKRD −0,16, Platte −0,56…−0,16, XPS −0,70, Magerbeton −0,80, Kies −1,00); Verbund „BP 100 FBH-WU-XPS“ (1000 mm) |

## Stand der Befunde aus dem ersten Bericht
| # | Befund | Stand |
|---|---|---|
| A1–A3 | veraltete Gewerke | behoben (alles aus v3 erzeugt) |
| B1 | lichte Höhe 2,51 m | behoben: Geschosshöhe 3,10 m, 2,61 m (am Terrassen-Südrand 2,566 m) |
| B2 | Terrassenanschluss PH | gelöst als Ausnahme mit Rinne und Überdachung, **Abdichter/Statiker bestätigen**; Rohdecke mit 2 % Gefälle |
| B3 | Balkone OG1 | Kragplatte 20 cm, Isokorb K als Annahme, Gefälle 2 %; Statik und Hersteller offen |
| B4 | Schall Lift/Technik | Lift/Technik grenzen nur noch an Bad, Dusche/WC, Ankleide, Stiegenhaus; Nachweis offen |
| B5 | Technik/Müll/Fahrrad | Müll- und Fahrradraum im Nebengebäude; Technik 8 m² (Hausanschluss, Verteiler, Wärmepumpe), Pufferspeicher in der Technik OG1, Außeneinheit nicht verortet |
| B6 | Fenster | weiter offen (Uw, g-Wert, sommerlicher Wärmeschutz: Fenster 39 % der Außenwandfläche, Wohnküchen 64 %) |
| B7 | Attika/Dach | Details in `aufbauten/DETAILS.md`; Schachtkopf OK 10,35 (Annahme) |
| B8 | Sockel/Gründung | Gelände −0,30, Sockel +0,30, Frostschürze UK −1,30; Baugrundgutachten offen, Liftgrube bei Grundwasser ≥ −0,5 m nicht auftriebssicher |
| B9/B10/B11 | Schall Trennwand, Brandschutz, Höhe/Abstände | offen (Nachweise), Gebäudehöhe über Gelände 9,75 m, mit Attika 10,25 m, mit Schachtkopf 10,65 m gegen Bebauungsplan prüfen |

## Neue offene Punkte
1. Terrassen-U-Wert 0,187 hat nur bis λ 0,0237 Reserve (Annahme λ 0,022).
2. Sockelabdichtung (±0,00) fällt mit OKFF und Arbeitsfuge zusammen.
3. Garage ohne Gehtür, Revisionszugang Schacht PH, Stufe/Rampe zur EG-Terrassentür, Höhenlage Garage/Weg.
4. Statik: Überzug über dem OG1-Flur (Wandstück y 6,5–7,8), Überzug unter der PH-Südwand, Knick der geneigten Rohdecke bei y = 2,2, Randüberzug PH-Glasfront West, Sturz des 1,3-m-Durchgangs.
5. Lage des öffentlichen Weges (Ostgrenze, Annahme) und Garagenabstände (3 m statt 5 m) laut Bauordnung.
6. Wärmebrücken Σψ·l ≈ 35,6 W/K, alle ψ-Werte Annahmen.
7. Wohnküche 35,8 m² (statt 48,8 m² in v1) als bewusster Kompromiss für den Schallschutz am Kern.

Alle Werte sind Entwurfsannahmen. Norm- und Gesetzeswerte wurden nicht am Normtext verifiziert.
