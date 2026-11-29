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
