# Aufbauanleitung Archicad 29 (für die lokale Claude-Sitzung mit Tapir)

Projekt Mehrparteienhaus St. Veit an der Glan (EG 2 Whg, OG1 2 Whg, Penthouse), Grundstück 50 x 40 m.
Ziel: Das Archicad-Modell stimmt in Geschossen, Höhen, Wänden, Türen, Fenstern und Zonen mit `entwurf_final/raumliste.json` (Planung **v3**) überein. v3 neu gegenüber v2: PH-Wand x = 5,5 durchgehend y 6,5–13 mit Durchgang 1,3 m, Terrassen-Rohdecke PH und Balkon-Kragplatten 2 % nach Süden geneigt, Gelände −0,30 an der Fassade mit 2 % Gefälle, Sockelzone, Eingänge mit Rinne, Liftschachtkopf OK +10,35.

## 0. Grundregeln

- **Verbindliche Quelle:** `entwurf_final/raumliste.json` (v3) und `entwurf_final/HOEHEN.md` (v3, Änderungsliste v2→v3 in `entwurf_final/BESCHREIBUNG.md`). Der maschinenlesbare Auszug ist `archicad/build_plan.json` (Meter, aus der Raumliste abgeleitet, Skript `archicad/gen_build_plan.py`). Bei Widerspruch gilt die Raumliste. Raumprogramm, Wandlagen und Höhen nicht ändern.
- Das IFC `ifc/wohnhaus.ifc` (Skript `ifc/build_ifc.py`) ist eine Kontrollvorlage: gleiche Daten, gleiche Anzahl. Es kann in Archicad geöffnet werden, um Lage und Höhen zu vergleichen (auch die geneigten Platten und das Gelände), ist aber nur Rohbaugeometrie. Das Modell wird mit echten Archicad-Bauteilen (Verbundbauteile) aufgebaut.
- Nach **jedem Schritt** prüfen (Abschnitt 8). Nichts als „erledigt“ melden, was nicht in Archicad kontrolliert wurde (Elementanzahl, Höhe, Ansicht).
- Stil (Schwarz-Weiß, Möbel farbig) siehe `archicad/STIL_ENTWURF.md`; wird erst nach dem Modellaufbau eingerichtet.
- Alle Annahmen in der Raumliste (`meta.annahmen`) bleiben Annahmen, auch im Archicad-Modell (Türhöhe 2,10 m, Fensterlagen, Möbel).

## 1. Vorbereitung und Tapir

1. Archicad 29 starten, neues Projekt: Einheiten Meter (Länge m, Fläche m², Winkel Grad), Raster/Genauigkeit 3 Stellen.
2. **Tapir-Befehle ermitteln, nichts erfinden.** Die Eingabeschemas der Tapir-Befehle (Befehlsnamen und Parameter) stehen im Add-on und können aus `C:\Users\s.kogler\Downloads\tapir\TapirAddOn_AC29_Win.apx` gelesen werden (zusätzlich die Tapir-Dokumentation zu dieser Version). Erst die tatsächlich vorhandenen Befehle auflisten, dann je Arbeitsschritt (Geschosse, Bauteile, Wände, Platten, Türen/Fenster, Zonen, Objekte) festhalten, ob ein Tapir-Befehl dafür existiert und welche Parameter er verlangt. Befehle oder Parameter, die im Schema nicht stehen, werden nicht verwendet.
3. Verbindung testen (z. B. einen lesenden Befehl wie Projektinfo/Geschosse abfragen, sofern im Schema vorhanden) und das Ergebnis dokumentieren.
4. Was Tapir nicht kann (typisch zu prüfen: Verbundbauteile anlegen, Baustoffe, Stiftsatz, Grafische Überschreibung, Layouts, Referenzlinienlage): kurze manuelle Anleitung für die Benutzeroberfläche schreiben oder über IFC-Import bzw. die Archicad-Python-API lösen, und dem Auftraggeber melden.
5. `build_plan.json` einlesen (Python 3). Alle Zahlen für Positionen, Höhen und Anzahl kommen daraus, nicht aus dem Gedächtnis.

## 2. Koordinaten, Ursprung, Offset

- **Haus-lokal** (Raumliste): x West→Ost 0–26, y Süd→Nord 0–13 (Penthouse ab y = 2,2), Einheit m. Der Punkt (0|0) ist der Schnittpunkt der Wandachsen der Südwestecke.
- **Projektnullpunkt in Archicad = Haus-Ursprung (0|0).** Dann sind die Werte aus `build_plan.json` ohne Umrechnung zu verwenden.
- Wandachse = Linienzug der Raumliste. Die Außenwand (38 cm) liegt mit je 19 cm beiderseits der Achse. Außenkante Baukörper: x −0,19 … 26,19, y −0,19 … 13,19.
- **Grundstück:** Das Haus liegt auf dem Grundstück bei (12 | 8). Grundstückskoordinaten = Haus-lokal + (12, 8). Nur für Nebengebäude, Lageplan und Zufahrt relevant; `build_plan.json → nebengebaeude` enthält beide Systeme (`rect_abs`, `rect_lokal`). Das Grundstück 0–50 x 0–40 liegt dann in Haus-lokal bei −12 … 38 / −8 … 32.
- Höhen: OKFF EG = ±0,00 (Geschossbezug, Projekt-Nullpunkt Z = 0). **v3:** Gelände-OK an der Fassade −0,30 (2 % Gefälle von der Fassade weg, Annahme), siehe 6.13; Höhen über Gelände sind je +0,30 m (Substrat 9,75 / Attika 10,25 / Schachtkopf 10,65).

## 3. Geschosse

Geschosse anlegen bzw. anpassen (Namen exakt wie unten, weil das Vergleichsskript die Geschosse am Namen erkennt):

| Name | Höhe (OKFF) | Höhe bis nächstes Geschoss |
|---|---|---|
| EG | ±0,00 | 3,10 |
| OG1 | +3,10 | 3,10 |
| PH | +6,20 | (Dach, siehe Abschnitt 7) |

Geschosshöhe 3,10 ist verbindlich (alle Geschosse). Wände reichen **nicht** exakt von Geschoss zu Geschoss, sondern von OKRD (Rohdecke) bis UK der Rohdecke darüber; die Basis/Oberkante der Wände wird relativ zum Geschoss gesetzt (Werte `basis_relativ_geschoss_m` und `hoehe_m` je Wand in `build_plan.json`):

| Geschoss | Wand von (abs.) | Wand bis (abs.) | Basis relativ zum Geschoss | Höhe |
|---|---|---|---|---|
| EG | −0,16 (OKRD Bodenplatte) | +2,62 | −0,16 | 2,78 |
| OG1 | +2,90 (OKRD) | +5,72 | −0,20 | 2,82 |
| PH | +6,00 (OKRD) | +8,82 | −0,20 | 2,82 |

Lichte Raumhöhe überall 2,61 m = 3,10 − 0,20 − 0,28 − 0,01 (EG: 0,16 Fußbodenaufbau statt 0,20, Wände stehen auf −0,16, lichte Höhe ebenfalls 2,61).

**v3, Ausnahme OG1-Südstreifen (y 0–2,2, unter der Dachterrasse):** Die Rohdecke darüber ist 2 % nach Süden geneigt (UK +5,72 bei y = 2,2 → +5,676 bei y = 0). Die OG1-Wände, die in diesen Streifen reichen (`z_bis_bei_y0_m` in `build_plan.json`: W-OG1-12, -14, -18, -19, -20, -21, -22, -25, -28), haben Oberkante +5,72 ab y = 2,2 und fallen im Streifen auf +5,676 bei y = 0 (Wandkopf an die geneigte Deckenunterkante anpassen, z. B. „Oberkante an Decke/Platte anpassen“ bzw. Wandoberkante auf die geneigte Terrassenplatte beschneiden). Die Südwand W-OG1-01 (y = 0) endet bei +5,676. Lichte Höhe im Streifen 2,61 m (y = 2,2) → 2,566 m (y = 0, ≥ 2,55).

## 4. Verbundbauteile (Archicad-Bauteile)

Vorlage: `aufbauten/archicad_aufbauten.json` (Schichten außen→innen bzw. oben→unten mit Dicken in mm). Pro Eintrag ein Verbundbauteil gleichen Namens anlegen, Baustoffe mit passender Schraffur/Füllung (Stil siehe `STIL_ENTWURF.md`: im Entwurf wird der tragende Kern schwarz). Den **Kern** (tragender Stahlbeton) als Kernschicht markieren.

| Archicad-Name | Verwendung | Gesamtdicke | Kern / Hinweis |
|---|---|---|---|
| AW 38 STB-WDVS | Außenwände | 380 mm | Stahlbeton 200 |
| WTW 34 STB-VS | Wohnungstrennwand (Wohnung↔Wohnung, Kern↔Wohnung) | 340 mm | Stahlbeton 250; Vorsatzschale 75 mm (Dämmung 50 + GKP 25) |
| STW 37 STB-MW | Stiegenhauswand (Wohnung↔Stiegenhaus) | 370 mm | Stahlbeton 250; Mineralwolle 100 |
| GD 49 STB-FBH | Geschossdecken über EG und OG1 | 490 mm | Stahlbeton 280; Fußbodenaufbau 200 oben, Putz 10 unten |
| FD 64 STB-Gruendach | Dachplatte Penthouse | 638 mm | Stahlbeton 280; Dachaufbau 348 |
| TD 46 STB-Terrasse | Terrassendecke PH (Dach über OG1) | 458 mm | Stahlbeton 280; Aufbau 168 (Belag-OK +6,168). **v3: Rohdecke selbst 2 % geneigt, PIR konstant 110, Belag eben (siehe unten)** |
| BP 100 FBH-WU-XPS | Bodenplatte EG (v3-Stand der JSON; vorher „BP 80“) | 1000 mm (Schichtsumme 1000,2 mit Fußbodenaufbau und Kies) | WU-Beton 400; siehe Hinweis |
| BA 37 STB-Kragplatte | Balkone OG1 | 370 mm | Stahlbeton-Kragplatte 200, **v3: 2 % geneigt**; Belagaufbau 170 (Anschluss) bis 214 (Rand) darüber |

**Nicht in `archicad_aufbauten.json` enthalten, daher als Einfachbauteile anzulegen** (Werte aus `wandtypen.md`/`wandtypen.json`):

| Archicad-Name | Verwendung | Dicke |
|---|---|---|
| TIW 20 STB | tragende Innenwand, Stahlbeton C30/37 | 200 mm |
| NIW 11,5 | nichttragende Innenwand (Ziegel/Trockenbau inkl. Putz) | 115 mm |
| KW 25 STB | Kernwand Kern↔Kern (Lift/Technik/Schacht/Stiegenhaus untereinander), nur Stahlbeton | 250 mm |

**Hinweis Bodenplatte:** `archicad_aufbauten.json` führt die Bodenplatte jetzt als **BP 100 FBH-WU-XPS** mit 1000 mm Gesamtdicke (Fußbodenaufbau 160 + WU-Beton 400 + XPS 140 + Magerbeton 100 + Kies 200). Alternativ stehen dort getrennte Bauteile „Fussbodenaufbau EG 160“, „Bodenplatte-Rohbau 400“, „Unterbau 440“ (nicht zusätzlich zum Gesamtverbund verwenden). Welche Variante in Archicad gebaut wird (ein Verbund oder drei Platten), mit dem Auftraggeber abstimmen; Kontrolle: WU-Beton OK −0,16 / UK −0,56. Der Name „BP 80“ aus älteren Ständen gilt nicht mehr.

**Stand v3 von TD 46 und BA 37:** `aufbauten/archicad_aufbauten.json` ist auf v3 nachgeführt (TD 46 auf geneigter Rohdecke mit PIR 110 konstant, BA 37 geneigt). Zur Kontrolle gelten die Werte aus `raumliste.json → PH.balkone_terrassen / OG1.balkone_terrassen` (`build_plan.json → verbund_v3_kontrolle`); bei Abweichung gilt die Raumliste:
- **TD 46 (v3), von oben nach unten:** Feinsteinzeug 20 · Stelzlager höhenverstellbar **20 (Tür, y = 2,2) bis 64 (Südrand, y = 0)** · Schutz-/Drainagematte 5 · Abdichtung Bitumen 8 · PIR 110 (konstant, parallel zur Rohdecke) · Dampfsperre 5 · Stahlbeton 280 (2 % nach Süden geneigt, Dicke konstant) · Deckenputz 10. Belag eben auf +6,168.
- **BA 37 (v3):** Feinsteinzeug 20 · Stelzlager **130 (Anschluss) bis 174 (Rand)** · Abdichtung/Schutzlage 20 · Stahlbeton-Kragplatte 200, 2 % nach außen geneigt. Belag eben auf +3,07.
Die JSON-Verbünde beschreiben TD 46 an der Tür (Stelzlager 20, Gesamt 458 mm) und BA 37 am Anschluss (370 mm). In Archicad hat ein Verbundbauteil konstante Schichtdicken: Die geneigte Stahlbetonplatte wird als Decke mit Neigung gebaut, die darüberliegenden Schichten (Stelzlagerzone 20–64 bzw. 130–174 mm variabel, Belag eben) sind getrennte Flächen oder ein vereinfachter Verbund (so auch der Hinweis in der JSON für TD 46). Das mit dem Auftraggeber abstimmen, nicht selbst vereinfachen.

### Referenzlinie der Verbundwände (Kernwand IFC 25 cm gegen Archicad-Verbund 34 / 37 cm) – zuerst Probewand bauen

Die Raumliste und das IFC führen für Wohnungstrenn- und Kernwände nur den Rohbau: **25 cm Stahlbeton, Achse = Linienzug der Raumliste** (Raumkanten = Wandachse, Achsmaß-Flächen). Die Archicad-Verbundbauteile sind dicker: **WTW 34** (Innenputz 15 + Stahlbeton 250 + Mineralwolle 50 + GKP 25 = 340 mm) und **STW 37** (Innenputz 15 + Stahlbeton 250 + Mineralwolle 100 + Spachtel 5 = 370 mm); bei der AW 38 liegt der Stahlbetonkern (200 mm) nicht in der Mitte der 380 mm. Die Kernmitte liegt gegenüber der Verbundmitte versetzt:

| Verbund | Gesamtdicke | Kernmitte zur Verbundmitte | Folge bei Referenzlinie = Verbundmitte |
|---|---|---|---|
| AW 38 STB-WDVS | 380 mm | 75 mm Richtung innen | Raumliste/IFC legen die AW-Achse in die Gesamtmitte (19 cm je Seite): **Referenzlinie Mitte Gesamtdicke ist hier richtig** |
| WTW 34 STB-VS | 340 mm | 30 mm Richtung Putzseite (erste Schicht) | Kern säße 30 mm neben der Raumlisten-Achse |
| STW 37 STB-MW | 370 mm | 45 mm Richtung Putzseite (erste Schicht) | Kern säße 45 mm neben der Raumlisten-Achse |

Vorgehen (verbindlich, vor dem Massenaufbau):
1. **Probewand** je Typ bauen: STW 37 (z. B. W-EG-19, x = 11, y 6,5–13 genügt als Test) und WTW 34 (z. B. W-EG-04, y = 2,5, x 11–15), AW 38 (z. B. W-EG-01).
2. In den Wandeinstellungen die **Referenzlinienlage** wählen. Falls Archicad für Verbundwände eine Lage am Kern anbietet (z. B. Kernmitte), diese verwenden; sonst Referenzlinie + Versatz setzen. Die Lage **am Ergebnis messen**: Bei WTW 34 / STW 37 müssen die Stahlbetonkern-Oberflächen ±12,5 cm zur Linienzug-Achse liegen; Putz, Vorsatzschale bzw. Mineralwolle stehen zusätzlich außerhalb dieser 25 cm. Bei der AW 38 gilt die Gesamtmitte als Achse (Kernflächen dann 2,5 cm außen und 17,5 cm innen von der Achse, Außenkante Baukörper −0,19 / 26,19).
3. Seitenzuordnung (Spiegelung) prüfen: Bei WTW 34 steht die Vorsatzschale auf **einer** Seite (die Wohnungsseite des einen Raums), bei STW 37 die Mineralwolle auf der **Stiegenhaus**seite bzw. so, wie es der Aufbau in `aufbauten.md` vorgibt; Wand ggf. spiegeln. Die Raumliste legt nur für W-PH-14 die Vorsatzschale fest (Westseite, Wohnen/Essen).
4. Erst wenn die Probewand stimmt (Kernlage, Seite, Verschneidung mit AW/TIW), den Wandtyp für alle Wände dieses Typs übernehmen. Ergebnis (gemessene Lage, gewählte Referenzlinie, Versatz) dem Auftraggeber melden.
5. Folge für Zonen: Archicad-Netto-Zonen an WTW/STW-Wänden sind wegen Putz/Vorsatzschale/Dämmung kleiner als `rect_netto` aus dem IFC (Rohbaumaß). Das ist erwartet und **kein** Fehler der Raumliste; Abweichungen > ca. 1 % je Raum mit Ursache (Aufbaustärken) melden.

## 5. Mapping Wandtyp (Raumliste) → Archicad-Bauteil

Das Feld `archicad_bauteil` je Wand steht fertig in `build_plan.json → elemente.<Geschoss>.waende` (identisch zu `Archicad_Bauteil` im IFC). Regeln (identisch zum IFC-Skript):

| Raumliste `typ` | Bedingung | Archicad-Bauteil | Dicke (Rohbau) | tragend |
|---|---|---|---|---|
| AW | – | AW 38 STB-WDVS | 38 cm | ja |
| WTW/KW | Stiegenhaus ↔ Wohnung | **STW 37 STB-MW** (Stiegenhauswand) | 25 cm Kern | ja |
| WTW/KW | Wohnung ↔ andere Wohnung; Technik/Lift/Schacht ↔ Wohnung | **WTW 34 STB-VS** (Wohnungstrennwand) | 25 cm Kern | ja |
| WTW/KW | Kern ↔ Kern (Stiegenhaus/Lift/Technik/Schacht untereinander), auch Wand nur innerhalb einer Wohnung | **KW 25 STB** (Kernwand) | 25 cm | ja |
| TIW | – | TIW 20 STB | 20 cm | ja |
| NIW | – | NIW 11,5 | 11,5 cm | nein |

**Eindeutige Zuordnung der 18 WTW/KW-Wände aus `raumliste.json`.** Die Raumliste führt nur „WTW/KW“; die Klasse ergibt sich aus den Räumen beidseits der Wandachse. Mehrere Wände laufen über Abschnitte mit verschiedenen Nachbarn. Regel: Jeder Abschnitt wird klassifiziert (STW, WTW, KW, INTERN = beide Seiten dieselbe Wohnung), die **Wand erhält die höchste Klasse STW > WTW > KW**. Eine Raumlisten-Wand bleibt **eine** Archicad-Wand (Elementanzahl!), die Abschnitte stehen zur Information in `build_plan.json → …waende[].abschnitte` und im IFC (`Pset_Wohnanlage.Zuordnung_Abschnitte`). Zusammenfassung `build_plan.json → wandzuordnung_wtw_kw`:

| Bauteil | EG | OG1 | PH |
|---|---|---|---|
| **STW 37 STB-MW** Stiegenhauswand | W-EG-19, W-EG-21 | W-OG1-19, W-OG1-21 | W-PH-13, W-PH-16 |
| **WTW 34 STB-VS** Wohnungstrennwand | W-EG-04, W-EG-20 | W-OG1-04, W-OG1-20 | W-PH-05, W-PH-14 (mit Vorsatzschale) |
| **KW 25 STB** Kernwand | W-EG-05, W-EG-08 | W-OG1-05, W-OG1-08 | W-PH-02, W-PH-15 |

Je Wand die Abschnitte (Klasse je Abschnitt; die Wandklasse ist die höchste):

| Wand | Linienzug (Achse) | Bauteil | Abschnitte |
|---|---|---|---|
| W-EG-04 | (11|2.5) → (15|2.5) | WTW 34 STB-VS | x 11–15 WTW |
| W-EG-05 | (13|4) → (15|4) | KW 25 STB | x 13–15 KW |
| W-EG-08 | (11|6.5) → (15|6.5) | KW 25 STB | x 11–15 KW |
| W-EG-19 | (11|0) → (11|13) | STW 37 STB-MW | y 0–2.5 INTERN; y 2.5–6.5 WTW; y 6.5–13 STW |
| W-EG-20 | (13|0) → (13|6.5) | WTW 34 STB-VS | y 0–2.5 WTW; y 2.5–6.5 KW |
| W-EG-21 | (15|0) → (15|13) | STW 37 STB-MW | y 0–2.5 INTERN; y 2.5–6.5 WTW; y 6.5–13 STW |
| W-OG1-04 | (11|2.5) → (15|2.5) | WTW 34 STB-VS | x 11–15 WTW |
| W-OG1-05 | (13|4) → (15|4) | KW 25 STB | x 13–15 KW |
| W-OG1-08 | (11|6.5) → (15|6.5) | KW 25 STB | x 11–15 KW |
| W-OG1-19 | (11|0) → (11|13) | STW 37 STB-MW | y 0–2.5 INTERN; y 2.5–6.5 WTW; y 6.5–13 STW |
| W-OG1-20 | (13|0) → (13|6.5) | WTW 34 STB-VS | y 0–2.5 WTW; y 2.5–6.5 KW |
| W-OG1-21 | (15|0) → (15|13) | STW 37 STB-MW | y 0–2.5 INTERN; y 2.5–6.5 WTW; y 6.5–13 STW |
| W-PH-02 | (13|4) → (15|4) | KW 25 STB | x 13–15 KW |
| W-PH-05 | (11|6.5) → (15|6.5) | WTW 34 STB-VS | x 11–15 WTW |
| W-PH-13 | (11|6.5) → (11|13) | STW 37 STB-MW | y 6.5–8 INTERN; y 8–13 STW |
| W-PH-14 | (11|2.2) → (11|6.5) | WTW 34 STB-VS | y 2.2–6.5 WTW |
| W-PH-15 | (13|2.2) → (13|6.5) | KW 25 STB | y 2.2–6.5 KW |
| W-PH-16 | (15|2.2) → (15|13) | STW 37 STB-MW | y 2.2–6.5 WTW; y 6.5–8 INTERN; y 8–13 STW |

Lesehilfe: x 11 / 13 / 15 sind die Kernlängswände zwischen Wohnungen und Kern; y 2,5 / 4 / 6,5 sind die Kern-Querwände (EG/OG1; im PH y 2,2 / 4 / 6,5). W-EG-19/-21 (und OG1) laufen über Bad|Dusche (INTERN), Ankleide|Technik bzw. Schacht/Lift (WTW) und Flur/Kind 2|Stiegenhaus (STW): ein Bauteil für die ganze Wand = STW 37 (strengste Klasse). W-EG-20 trennt in y 0–2,5 Whg 1 | Whg 2 (WTW) und im Kern (KW): ein Bauteil = WTW 34. Falls der Auftraggeber die Wände abschnittsweise teilen will (Archicad-Wand je Abschnitt), ändert sich die Wandzahl im Vergleichsskript: nur nach Rücksprache.
Die Zuordnung ist abgeleitet (die Raumliste unterscheidet nur „WTW/KW“); bei Zweifel mit dem Auftraggeber klären. Die eine Wand mit `vorsatzschale: true` (W-PH-14, x = 11, y 2,2–6,5, Penthouse) bekommt die Vorsatzschale (Mineralwolle 50 + GKP 2 x 12,5 = 75 mm) auf der Westseite (Wohnen/Essen).

## 6. Reihenfolge des Aufbaus

Immer ein Geschoss abschließen und prüfen (Abschnitt 8), dann das nächste.

**6.1 Bodenplatte (EG-Ebene, vor den EG-Wänden)**
- Platte mit Verbund BP 100 FBH-WU-XPS (bzw. getrennte Bauteile, siehe Abschnitt 4), Umriss `build_plan.json → platten[PL-BP].polygon` (−0,19/−0,19 bis 26,19/13,19).
- **Höhen:** WU-Beton-Bodenplatte **Oberkante −0,16, Unterkante −0,56**; darüber Fußbodenaufbau 0,16 bis OKFF ±0,00; darunter XPS bis −0,70, Magerbeton bis −0,80, Kies bis −1,00. Die Oberkante des Verbundbauteils liegt damit bei ±0,00 (Fußbodenaufbau ist Teil des Verbunds). Nach dem Setzen die Höhe der WU-Beton-Schicht kontrollieren: OK −0,16, nicht ±0,00.
- Liftgrube: Annahme −1,50 unter OKFF im Schacht K:LI (x 13–15, y 4–6,5), nur falls modelliert; als Annahme kennzeichnen.

**6.2 EG**
1. Wände aus `elemente.EG.waende` (28): Linienzug start→ende, Bauteil `archicad_bauteil`, Basis −0,16, Höhe 2,78. AW-Enden an den Ecken um 0,19 m verlängern (`aw_enden_verlaengern_um_m`) bzw. die Ecken per Verschneidung sauber ausbilden. Priorität/Verschneidung (tragende Wände vor Trennwänden) prüfen.
2. Fenster (21) und Türen (26) in die Wände setzen (Abschnitt 6.6).
3. Zonen (26) anlegen (Abschnitt 6.7).
4. Terrassen auf Gelände EG (`terrassen_eg`, 2 Stück): **v3 Belag-OK −0,20 an der Fassade** (Gelände −0,30 + Aufbau 0,10, Annahme), 2 % von der Fassade weg (Rand −0,244), lichte Höhe unter der Balkonplatte 2,90 m. **Offen:** Stufe 0,20 m (Belag −0,20 → Schwelle ±0,00) oder Rampe/Podest zur Terrassentür: vom Planer zu entscheiden, nicht selbst festlegen. Gelände, Sockel und Eingänge siehe 6.13.
5. Prüfung Abschnitt 8, IFC-Export und Vergleich.

**6.3 Geschossdecke über EG (im Geschoss OG1)**
- Platte GD 49 STB-FBH, Umriss `platten[PL-GD1]`: Oberkante Verbund = OKFF OG1 (+3,10), Dicke 0,49 → Rohdecke OK +2,90 / UK +2,62 (Dicke 0,28), Putz bis +2,61.
- Treppenöffnung (x 11,125–14,875, y 8,4–12,875) im Kern ausnehmen.

**6.4 OG1**
Wie EG: Wände (28, Basis −0,20, Höhe 2,82), Fenster 21, Türen 25, Zonen 26. Dann **Balkone** (6.8) in OG1.

**6.5 Geschossdecke über OG1 und Terrassendecke (im Geschoss PH)**
- Platte GD 49 STB-FBH ab dem **Knick y = 2,2** bis y 13,19 (`PL-GD2`, Rohdecke OKRD +6,00, UK +5,72), Treppenöffnung wie oben.
- **Terrassendecke `PL-TD` (y −0,19 bis 2,2), v3 geneigt:** Die Stahlbeton-Rohdecke (Dicke konstant 28 cm) fällt **2 % nach Süden** (44 mm über 2,2 m), **Knick/Fußlinie der Neigung bei y = 2,2**. In Archicad als **Decke (Slab) mit Neigung** anlegen (Neigung durch Höhen an der Kante y = 2,2 und an der Südkante bzw. über die Neigungseinstellungen der Decke; die tatsächlich vorhandenen Möglichkeiten in der Archicad-Version bzw. im Tapir-Schema nachsehen, nichts annehmen). Höhen (Formel in `build_plan.json → platten[PL-TD].hoehen_formel`: OK(y) = 6,000 − 0,02 · (2,2 − y), UK = OK − 0,28):

  | y | Rohdecke OK | Rohdecke UK |
  |---|---|---|
  | 2,2 (Tür, Knick) | +6,000 | +5,720 |
  | 0 (Südrand/Achse S-Fassade) | **+5,956** | **+5,676** |
  | −0,19 (Außenkante, Plattenende im Modell) | +5,952 | +5,672 |

- Aufbau darüber (v3): Dampfsperre 5 + PIR 110 (konstant, **parallel zur geneigten Rohdecke**) + Abdichtung 8 + Schutz-/Drainagematte 5 = 128 mm; darüber Stelzlager höhenverstellbar (20 mm bei y = 2,2, 64 mm bei y = 0) und Feinsteinzeug 20 mm; **Belag eben auf +6,168** (3,2 cm unter OKFF PH). **Kein Deckenversprung.**
- Entwässerungsrinne (Gitterrost ca. 10 cm) vor den Fenstertüren/Hebeschiebetüren, x 0,4–10,4, Rost-OK = Belag-OK; Abdichtungsanschluss an der Tür nur mit Rinne + Überdachung als Ausnahme (Abdichter bestätigt, „zu prüfen“). Geländer Dachterrasse 1,00 m ist Annahme.
- Lichte Höhe OG1 unter der Terrasse: 2,61 m (y = 2,2) → **2,566 m** (y = 0, ≥ 2,55); die OG1-Südwände enden an der geneigten Unterkante (siehe Abschnitt 3).
- Statik (Vermerk V-01 in `raumliste.json`): Überzug/Unterzug unter der PH-Südwand y = 2,2 (Statiker), Knick/Bewehrung/Durchbiegung der Rohdecke offen.

**6.6 Fenster, Türen**
- Positionen aus `elemente.<Geschoss>.fenster` (Wand, `achse_koordinate`, `von_m`–`bis_m` längs der Wandachse, Brüstung, Höhe, Art F/FT/EV) und `tueren` (Wand-ID, `position_mitte`, Breite, Höhe 2,10 m). Jeder Eintrag nennt die Wirtswand (`wand_id`).
- Aufschlag: `aufschlag.band_bei` = Seite des Türbands entlang der Wand (kleineres/größeres x bzw. y), `schwenkt_nach` = Seite, zu der das Blatt öffnet, `schwenkt_in_raum` = Zielraum. Je Aufschlagkombination eine Tür im Plan optisch kontrollieren (Schwingbogen, Spiegelung).
- Lift = Schiebetür (kein Aufschlag). In PH gibt es **zwei Öffnungen ohne Türblatt** (die Raumliste zählt sie als Tür): **T-PH-06** (Wand y = 6,5, Wohnen | Küche/Essen, **v3 Breite 2,0 m** statt 2,4 m, Pfeiler an der Wand) und **T-PH-07** (**neu v3**, Durchgang 1,3 m in der Wand x = 5,5 auf y = 7,55, mit Sturz, Annahme/Statiker). Beide als Tür-/Öffnungsobjekt ohne Blatt setzen, damit die Anzahl der Türen stimmt (PH 18). Wand W-PH-11 (x = 5,5) läuft **durchgehend y 6,5–13** (TIW 20 cm, Wandscheibe in Küche/Essen y 6,5–9, durchgehende Auflagerlinie, Vermerk V-02): eine Wand, der Durchgang ist eine Öffnung darin; der Wandabschnitt y 6,5–7,8 steht über dem OG1-Flur (Überzug/Wandscheibe, Statiker).
- Fenstergrößen: F Brüstung 0,90/Höhe 1,50, FT 0/2,20, EV 0/2,40 (aus der Raumliste, nicht aus den Fenster-Annahmen schätzen).

**6.7 Zonen**
- Je Eintrag in `elemente.<Geschoss>.raeume` eine Zone, Name = `name`, Nummer = `id`, Kategorie nach `wohnung` (Whg 1–4, PH, Kern → Zonengruppe „Wohnung 1“ … „Penthouse“, „Allgemein (Kern)“). Anzahl 26 / 26 / 19.
- Die Fläche der Raumliste ist **Achsmaß** (Rechteck bis Wandachse, z. B. Wohnnutzfläche 148 m² je Regelwohnung); Archicad liefert Nettoflächen. Erwartete Nettofläche je Raum: `rect_netto` (siehe auch IFC `NetFloorArea`); Summen je Wohnung im IFC: Whg 1–4 je 130,68 m², Penthouse 216,32 m², Kern 103,10 m². Abweichung bis ca. ±1 % ist durch Wandverschneidung erklärbar, mehr melden.
- Der Zonenrand liegt in Archicad an der Wandinnenseite (Nettozone, Ergebnis wie `rect_netto`). **v3-Besonderheit PH:** Küche/Essen (PH:W_KU, x 0–11, y 6,5–9) enthält jetzt die Wandscheibe x = 5,5 (y 6,5–9, TIW 20, Durchgang 1,3 m); Archicad zieht sie automatisch von der Zone ab (≈ 0,2 × 1,2 m Pfeiler/Wandstück, grob 0,24 bis 0,5 m²), das IFC `NetFloorArea` zieht sie nicht ab. Das bleibt **ein** Raum (Zonenzahl PH 19).

**6.8 Balkone OG1 und Terrassen**
- 2 Balkone (B-OG1-1 Whg 3 x 0–11, B-OG1-2 Whg 4 x 15–26), je 2,2 m tief, auf der Südseite: Kragplatte BA 37 STB-Kragplatte, **v3: Kragplatte 20 cm Dicke konstant, 2 % (44 mm) nach außen (Süden) geneigt**. In Archicad als **Decke mit Neigung**: Anschluss an der Fassade (y = 0) **OK +2,900 / UK +2,700**, freier Rand (y = −2,2) **OK +2,856 / UK +2,656** (Formel `balkone_og1[].hoehen_formel`: OK(y) = 2,900 + 0,02 · y). Umriss laut `balkone_og1[].polygon` (bis zur Außenkante der AW, y −0,19; dort OK +2,896).
- Aufbau (v3): Abdichtung/Schutzlage 20 parallel zur Platte, Stelzlager höhenverstellbar **130 (Anschluss) bis 174 (Rand)**, Feinsteinzeug 20; **Belag eben, OK +3,07** (3 cm unter OKFF OG1; Aufbau 170 mm am Anschluss, 214 mm am Rand), Geländer 1,00 m (OK +4,07).
- Isokorb Typ K thermisch getrennt (Annahme, Hersteller/Statik offen): als Eigenschaft/Text an der Platte vermerken, nicht modellieren.
- EG darunter: Terrasse (6.2 Punkt 4); Unterkante der Kragplatte verläuft 2,70 → 2,656 parallel zum Terrassenbelag, lichte Höhe überall 2,90 m.

**6.9 Dach (Geschoss PH, oben)**
- Dachplatte `PL-DACH`: Verbund FD 64 STB-Gruendach, Rohdecke OKRD **+9,10**, UK +8,82, Dachaufbau 0,348 → OK Substrat +9,448; Attika umlaufend H 0,50 über Substrat, d 0,25, OK +9,948 (Annahme).
- Gebäudehöhe 9,45 m (mit Attika 9,95 m, mit Schachtkopf 10,35 m) über OKFF EG; **über Gelände an der Fassade (−0,30) je +0,30 m: 9,75 / 10,25 / 10,65 m**. **v3 Liftschachtkopf: OK +10,35** (0,90 m über Dach OK 9,45 bzw. 0,40 m über Attika; Annahme, Überfahrt/Hersteller offen; Höhenbeschränkung laut Bebauungsplan prüfen).

**6.10 Kern: Stiegenhaus und Lift**
- Wände des Kerns kommen aus der Raumliste (x = 11, 15, Querwände y = 2,5 / 4 / 6,5 und Lift 13–15 x 4–6,5).
- Treppe schematisch (`build_plan.json → stiegenhaus`): zweiläufig, 2 x 9 Steigungen (17,2 cm), Auftritt 28 cm, Laufbreite 1,20 m, Zwischenpodest, EG→OG1 und OG1→PH. Nur ein Platzhalter, keine Ausführung.
- Lift: Schacht als Raum/Zone K:LI, Kabine optional als Objekt. Schachtkopf: Schachtwände über Dach bis **+10,35**.

**6.11 Nebengebäude (Garage, Müll-/Fahrradraum, Carport)**
- Daten in `build_plan.json → nebengebaeude` (absolut und lokal). Garage 41,4–47,0 / 7,6–13,0 (abs), Müll-/Fahrradraum 41,4–47,0 / 5,4–7,6, Carport 34,5–39,5 / 24–34 (offen, 4 Stellplätze).
- Wanddicke 0,25, Wandhöhe 2,60, Flachdach 0,20, Bodenplatte 0,20 sind **Annahmen**. Garage: 2 Tore Nord; Müll/Fahrrad: Tür West; Carport: 6 Stahlstützen 20 x 20, Dach OK 2,65.
- **v3 Eingang Garage/Zugang (E-2):** barrierefrei auf Schwellenniveau −0,02 (Annahme) mit Entwässerungsrinne vor beiden Garagentoren (Nord) und vor der Tür Müll-/Fahrradraum (West); Vorplatz ≤ 5 % von der Garage weg. **Annahme:** gleicher Höhenbezug wie das Haus (Platten/Schwellen im IFC bei OK 0,00); Höhenlage Garage/Weg/Zufahrt ist **offen** (Planer). Nebengebäude liegen nicht im Gelände-Netz des Hauses (6.13).
- Diese Elemente in eigenen Geschossen/Ebenen oder Ebene „Nebengebäude“ halten, damit sie die Zählung EG/OG1/PH nicht verfälschen (das Vergleichsskript erkennt die Geschosse am Namen „eg“, „og1“, „ph“; Nebengebäude-Geschosse deshalb z. B. „Garage“, „Muell-Fahrradraum“, „Carport“ nennen, nicht „EG Garage“).

**6.12 Möbel**
- `elemente.<Geschoss>.moebel` (58 / 58 / 38; v3: Insel nach Ost, Esstisch West): `art`, `raum`, `rect` (Haus-lokal). Objekte aus der Archicad-Bibliothek passend wählen (Küche, Insel, Sofa, Bett, Schrank, WC, Waschtisch, Dusche, Wanne, Waschmaschine, Trockner, Esstisch, Couchtisch, Sessel, Kommode, Regal, Schreibtisch), auf die Ebene „Möbel_Farbe“ (siehe `STIL_ENTWURF.md`). Das Vergleichsskript zählt Möbel nicht; Zählung manuell gegen `soll_anzahl`.

**6.13 Gelände, Sockel, Eingänge (v3)**
- **Gelände (Netz oder Decke):** Gelände-OK an der Fassade **−0,30** (Spritzwasserzone 30 cm), Gefälle **2 %** von der Fassade weg (Annahme, Grenze 5 %), rechnerisch an den Grundstücksgrenzen Süd −0,46, West/Ost −0,54 (Vermessung offen). In Archicad entweder als **Netz (Mesh)** über das Grundstück (Stützpunkte: Fassadenkante −0,30, Grundstücksgrenzen laut `build_plan.json → gelaende`) oder – einfacher – als **Decke mit Neigung** je Fassadenseite (2 % weg vom Haus). Das IFC (`IfcSite` mit Dreiecksnetz, Loch = Baukörper) dient als Kontrolle. Formel: Gelände-OK = −0,30 − 0,02 × Abstand zur Außenkante Fassade (x −0,19…26,19, y −0,19…13,19). Nebengebäude und Wege sind nicht eingearbeitet. Gelände ersetzt **nicht** die Geschosshöhen: Höhenbezug bleibt OKFF EG = ±0,00.
- **Sockel:** Sockelabdichtung und WDVS-Sockelprofil ≥ 30 cm über Gelände = **OK ≥ 0,00**; Perimeter-XPS ≥ 30 cm unter Gelände (hier bis −0,70 durchgehend). Im IFC je Fassadenseite ein `IfcCovering` (CLADDING, z −0,70 bis 0,00, 2 cm dick, Annahme). In Archicad Sockelzone als Wandschicht/Schicht im AW-Verbund oder als eigenes Bauteil bis 0,00; `aufbauten/DETAILS.md` (Sockel mit Gelände ±0,00 / +0,30) ist noch nachzuziehen (Stand v2).
- **Eingang Haustür Nord (E-1):** barrierefrei auf Schwellenniveau, Belag-OK außen **−0,02** (Annahme) mit **Entwässerungsrinne** (Rost-OK −0,02, Breite ca. 10 cm, über die Türbreite 1,2 m x 13,7–14,9); Eingangspodest (FW-1, 1,5 × 1,0 m) eben; Fußweg FW-2 ≤ 5 % bis Gelände −0,30 (≥ 5,6 m, FW-2 ca. 24 m vorhanden).
- **Eingang Garage/Zugang (E-2):** siehe 6.11.
- **EG-Terrassen:** siehe 6.2 Punkt 4 (Stufe/Rampe offen).

## 7. Wichtige Höhen auf einen Blick (OKFF EG = ±0,00)

| Ebene | Höhe |
|---|---|
| WU-Bodenplatte UK / OK | −0,56 / −0,16 |
| XPS / Magerbeton / Kies UK | −0,70 / −0,80 / −1,00 |
| OKFF EG / OG1 / PH | 0,00 / +3,10 / +6,20 |
| OKRD OG1 / PH | +2,90 / +6,00 |
| UK Rohdecke über EG / OG1 / PH | +2,62 / +5,72 / +8,82 |
| OKRD Dach / OK Substrat / OK Attika / OK Liftschachtkopf | +9,10 / +9,448 / +9,948 / **+10,35** |
| Balkon Kragplatte OK Anschluss → Rand (2 % geneigt) | +2,900 → **+2,856** (UK +2,700 → +2,656) |
| Balkon Belag (eben) / Geländer | +3,07 / +4,07 |
| Terrassen-Rohdecke PH OK Tür (y 2,2) → Südrand (y 0), 2 % geneigt | +6,000 → **+5,956** (UK +5,720 → +5,676) |
| Terrasse PH Belag-OK (eben) | +6,168 |
| Lichte Höhe OG1 unter Terrasse Tür → Südrand | 2,61 → 2,566 |
| Gelände an der Fassade / Grenze Süd / West, Ost | −0,30 / −0,46 / −0,54 |
| Sockelabdichtung OK / EG-Terrassenbelag OK Fassade → Rand / Eingang Belag außen | 0,00 / −0,20 → −0,244 / −0,02 |

## 8. Prüfschritte nach jedem Geschoss

1. **Elementanzahl in Archicad** (Interaktive Liste/Schedule oder per Tapir-Abfrage, sofern im Schema vorhanden) gegen `build_plan.json → soll_anzahl` bzw. `raumliste.json`:

| Geschoss | Wände | Türen | Fenster | Zonen | Möbel |
|---|---|---|---|---|---|
| EG | 28 | 26 | 21 | 26 | 58 |
| OG1 | 28 | 25 | 21 | 26 | 58 |
| PH | 23 | 18 | 18 | 19 | 38 |
| gesamt | 79 | 69 | 60 | 71 | 154 |

   Türen inkl. Lift (je Geschoss 1), Haustür (EG), Wohnungstüren und die beiden PH-Öffnungen ohne Blatt (T-PH-06, T-PH-07). Wenn Archicad Wände an Kreuzungen teilt oder zusammenführt, weichen die Wandzahlen ab: dann Wandlinien so modellieren, dass je Raumlisten-Wand genau eine Archicad-Wand entsteht (nicht durchgehende Wände über mehrere Raumlisten-Wände ziehen).
2. **Höhen:** Stichprobe je Geschoss: Wandbasis/-oberkante, Plattenober- und -unterkante (Tabelle Abschnitt 7), Bodenplatte OK −0,16. **v3 zusätzlich:** Terrassen-Rohdecke OK/UK bei y = 2,2 und y = 0 (+6,000/+5,720 bzw. +5,956/+5,676), Balkon-Kragplatte OK am Anschluss und am Rand (+2,900 / +2,856), Belag-OK Terrasse +6,168 und Balkon +3,07 (eben), OG1-Wandkopf im Südstreifen (+5,72 → +5,676), lichte Höhe OG1 am Südrand 2,566 m, Gelände an der Fassade −0,30 und 2 % Gefälle (z. B. −0,46 an der Südgrenze), Sockelabdichtung OK 0,00, Liftschachtkopf OK +10,35, EG-Terrasse Belag −0,20 → −0,244. Vorgehen: Schnitt/Ansicht durch x = 5 (Terrasse + Balkon + Gelände) anlegen und mit `ifc/vorschau.png` (Schnitt y–z bei x = 5,0) vergleichen.
3. **IFC-Export** des Archicad-Modells (Ablage > Speichern unter > IFC, Übersetzer so wählen, dass Geschosse als IfcBuildingStorey, Zonen als IfcSpace und Wände als IfcWall exportiert werden; Geschossnamen EG/OG1/PH unverändert lassen).
4. **Vergleichsskript** (das Skript nicht ändern):
   `python pruefung\vergleich_archicad_vs_raumliste.py <archicad_export.ifc>`
   Es zählt je Geschoss IfcWall (inkl. IfcWallStandardCase), IfcDoor, IfcWindow, IfcSpace gegen die Raumliste und endet mit „ALLES STIMMT“ oder „ABWEICHUNGEN gefunden“. Die Referenz `ifc/wohnhaus.ifc` (v3) besteht diese Prüfung: ALLES STIMMT (28/26/21/26, 28/25/21/26, 23/18/18/19).
5. Abweichungen zuerst im `build_plan.json` nachsehen (ID, Wand, Raum), nicht „anpassen, bis es passt“. Meldung an den Auftraggeber: Anzahl je Typ je Geschoss, Abweichung und Ursache.
6. Zwischenstand sichern (Projekt speichern, IFC ablegen), dann nächstes Geschoss.

## 9. Offene Punkte (an den Auftraggeber melden, nicht selbst entscheiden)

- Bodenplatte: Verbund BP 100 FBH-WU-XPS (1000 mm) oder drei getrennte Bauteile (Fussbodenaufbau EG 160 / Bodenplatte-Rohbau 400 / Unterbau 440): Entscheidung des Auftraggebers. `archicad_aufbauten.json` ist (parallel) auf v3 nachgeführt; `ifc/` und `archicad/` lesen den aktuellen Stand.
- Wanddicke Raumliste (25 cm Rohbau) gegen Verbunddicke WTW 34 / STW 37 und Lage des Stahlbetonkerns im Verbund (30 / 45 mm gegen Verbundmitte): Probewand und Referenzlinie (Abschnitt 4) – Ergebnis melden.
- Wandtypen TIW 20, NIW 11,5, KW 25 existieren noch nicht als Verbundbauteile.
- Mapping WTW/KW → WTW 34 / STW 37 / KW 25 ist abgeleitet (Abschnitt 5, je Wand die höchste Klasse; Wände mit gemischten Abschnitten bleiben eine Wand).
- **v3 offen (Planer/Statiker/Abdichter):** Stufe 0,20 m oder Rampe zur EG-Terrassentür; Gelände-Höhenbezug/Vermessung und Gefälle (2 % Annahme); Höhenlage Garage/Weg/Zufahrt (E-2); Stelzlager-Bereiche (Terrasse 20–64, Balkon 130–174 mm, Herstellerangaben); Abdichtung Terrassentür (nur mit Rinne + Überdachung, Ausnahme); PIR-Bemessungswert/Brandschutz; Statik Terrassen-Rohdecke (Knick y = 2,2, Bewehrung, Durchbiegung), Überzug unter PH-Südwand y = 2,2, Überzug/Wandscheibe über dem OG1-Flur (x = 5,5, y 6,5–7,8), Sturz Durchgang 1,3 m; Liftschachtkopf 10,35 und Bebauungsplan (Höhe über Gelände 10,65).
- Annahmen: Türhöhe, Fenster-/Türlagen, Aufschlag, Möbel, Nebengebäude-Maße, Attika, Liftgrube/-kopf, Treppenmaße, Dachterrassen-Geländer, Sockeldicke 2 cm im IFC, Eingangspodest 10 cm, Lage des öffentlichen Wegs (Ostgrenze).
- Offene Statik-/Hersteller-Punkte: Isokorb Typ K, Liftmaße.
- Nachzuziehen außerhalb von `archicad/` und `ifc/`: `aufbauten/DETAILS.md` (Terrasse, Balkon, Sockel), `tragwerk/`, `schnitte_ansichten/`, `elektro/` aus der v3-Raumliste.
- Tapir: welche Befehle im Schema der installierten Version existieren, siehe Abschnitt 1; Fehlendes manuell oder über IFC lösen.

## 10. Bauauftrag an die lokale Claude-Sitzung (Prompt zum Kopieren)

Den folgenden Block unverändert in die lokale Claude-Sitzung (Archicad 29, Windows) einfügen. Er verweist auf die Dateien im Projektordner und verlangt Kontrolle nach jedem Schritt.

````text
# Bauauftrag an die lokale Claude-Sitzung: Archicad-Modell Mehrparteienhaus St. Veit an der Glan (Planung v3)

Du baust in Archicad 29 das Modell des Mehrparteienhauses St. Veit an der Glan nach der Planung v3 auf. Antworte und dokumentiere auf Deutsch. Arbeitsordner ist der Projektordner Wohnanlage-StVeit (Pfad auf diesem Rechner ermitteln und nennen).

## Regeln (gelten für alle Schritte)
1. Verbindliche Quelle ist `entwurf_final/raumliste.json` (v3) mit `entwurf_final/HOEHEN.md`; bei Widerspruch gilt die Raumliste. Alle Zahlen (Positionen, Höhen, Anzahl) kommen aus `archicad/build_plan.json`, nicht aus dem Gedächtnis. Raumprogramm, Wandlagen und Höhen nicht ändern. Annahmen bleiben Annahmen und werden so benannt.
2. Lies zuerst `archicad/AUFBAU_ANLEITUNG.md` vollständig (Abschnitte 0–9) und folge ihr. `ifc/wohnhaus.ifc` ist nur Kontrollvorlage (Rohbaugeometrie), nicht die Grundlage des Modells.
3. Nichts über Tapir erfinden: Befehle und Parameter nur verwenden, die im Schema der installierten Tapir-Version stehen (Add-on `C:\Users\s.kogler\Downloads\tapir\TapirAddOn_AC29_Win.apx` bzw. die Dokumentation dieser Version). Erst die vorhandenen Befehle samt Eingabeschema auflisten, dann je Arbeitsschritt festhalten, ob es einen Befehl gibt. Was Tapir nicht kann, per Oberfläche, IFC-Import oder Archicad-Python-API lösen oder mir als manuellen Schritt mit Anleitung melden.
4. Nach jedem Schritt prüfen (Elementanzahl, Höhe, Ansicht). Nichts als erledigt melden, was nicht in Archicad kontrolliert wurde. Abweichungen zuerst in `build_plan.json` nachsehen (ID, Wand, Raum), nicht „anpassen, bis es passt“.
5. Dateien `entwurf_final/raumliste.json`, `pruefung/vergleich_archicad_vs_raumliste.py` und `archicad/build_plan.json` nicht ändern. Kein git commit/push. Zwischenstände im Archicad-Projekt speichern.

## Schritte
1. Vorbereitung: Archicad-Projekt (Meter, 3 Nachkommastellen), Projektnullpunkt = Haus-Ursprung (0|0|0). Tapir-Schema lesen und Verbindung testen (nur lesender Befehl, falls vorhanden); Ergebnis dokumentieren.
2. Geschosse EG (±0,00), OG1 (+3,10), PH (+6,20) mit exakt diesen Namen.
3. Verbundbauteile anlegen: AW 38 STB-WDVS, WTW 34 STB-VS, STW 37 STB-MW, GD 49 STB-FBH, FD 64 STB-Gruendach, TD 46 STB-Terrasse, BA 37 STB-Kragplatte, BP 100 FBH-WU-XPS aus `aufbauten/archicad_aufbauten.json` (Stand v3; Kontrollwerte `build_plan.json → verbund_v3_kontrolle`: Rohdecke geneigt, PIR konstant 110, Belag eben). Zusätzlich Einfachbauteile TIW 20 STB (200 mm), NIW 11,5 (115 mm), KW 25 STB (250 mm). Kernschicht (Stahlbeton) markieren. Ob die Bodenplatte als ein Verbund oder als drei getrennte Bauteile gebaut wird, melde ich dem Auftraggeber zur Entscheidung (nicht selbst festlegen).
4. **Probewand und Referenzlinie** (vor dem Massenaufbau): je eine Probewand AW 38 (W-EG-01), WTW 34 (W-EG-04) und STW 37 (W-EG-19) bauen. Referenzlinie so wählen (falls Archicad eine Lage am Kern anbietet, z. B. Kernmitte), dass bei WTW/STW die Stahlbetonkern-Mitte (25 cm) auf der Achse der Raumliste liegt (Kernoberflächen ±12,5 cm zur Achse), bei der AW die Gesamtmitte (19 cm je Seite). Lage nachmessen, Spiegelung/Seite (Vorsatzschale, Mineralwolle) prüfen und mir das Ergebnis (Referenzlinie, Versatz, gemessene Werte) melden. Der IFC-Kern ist 25 cm, die Archicad-Verbünde sind 34/37 cm dick: Kern- und Achslage dürfen nicht verrutschen. Erst danach weiterbauen.
5. Bodenplatte (BP 100 FBH-WU-XPS bzw. getrennte Bauteile) laut `platten[PL-BP]`: WU-Beton OK −0,16, UK −0,56, XPS bis −0,70, Magerbeton bis −0,80, Kies bis −1,00. Höhe der WU-Schicht prüfen.
6. EG: 28 Wände aus `elemente.EG.waende` (Linienzug = Achse, Bauteil `archicad_bauteil`, Basis −0,16, Höhe 2,78, AW-Enden 0,19 m verlängert), 21 Fenster, 26 Türen, 26 Zonen. Je Raumlisten-Wand genau eine Archicad-Wand. Wandzuordnung STW/WTW/KW exakt nach `build_plan.json → wandzuordnung_wtw_kw` (STW: W-EG-19, W-EG-21; WTW: W-EG-04, W-EG-20; KW: W-EG-05, W-EG-08). Prüfung nach Abschnitt 8 der Anleitung, dann IFC-Export und Vergleichsskript.
7. Geschossdecke über EG (GD 49, `PL-GD1`) mit Treppenöffnung; Terrassen auf Gelände EG mit Belag-OK −0,20 an der Fassade, 2 % von der Fassade weg (Stufe/Rampe zur Terrassentür ist offen: nicht selbst entscheiden, melden).
8. OG1: 28 Wände (Basis −0,20, Höhe 2,82; Wände im Südstreifen y 0–2,2 mit Wandkopf +5,72 → +5,676 an die geneigte Deckenunterkante), 21 Fenster, 25 Türen, 26 Zonen; Wandzuordnung (STW: W-OG1-19, W-OG1-21; WTW: W-OG1-04, W-OG1-20; KW: W-OG1-05, W-OG1-08). Balkone OG1 als **Decke mit Neigung**: Kragplatte 20 cm Dicke konstant, OK +2,900 am Anschluss → +2,856 am Rand (2 % nach Süden), Belag eben OK +3,07, Geländer OK +4,07, Isokorb nur als Vermerk.
9. Geschossdecke über OG1 (`PL-GD2`, ab Knick y = 2,2) und **Terrassendecke `PL-TD` als Decke mit Neigung**: OK +6,000 bei y = 2,2 → +5,956 bei y = 0, UK +5,720 → +5,676 (Dicke 0,28 konstant, Knick bei y = 2,2), Aufbau PIR 110 konstant parallel zur Rohdecke, Belag eben OK +6,168, Stelzlager 20 → 64 mm, Rinne x 0,4–10,4. Lichte Höhe OG1 darunter 2,566 m am Südrand kontrollieren.
10. PH: 23 Wände (Basis −0,20, Höhe 2,82; W-PH-11 x = 5,5 durchgehend y 6,5–13 als eine Wand, W-PH-14 mit Vorsatzschale 75 mm Westseite), 18 Fenster, 18 Türen (inkl. T-PH-06 Öffnung 2,0 m und T-PH-07 Durchgang 1,3 m ohne Türblatt, beide mit Sturz/Öffnungsobjekt), 19 Zonen (Küche/Essen bleibt ein Raum); Wandzuordnung (STW: W-PH-13, W-PH-16; WTW: W-PH-05, W-PH-14; KW: W-PH-02, W-PH-15).
11. Dach (`PL-DACH`): FD 64, OKRD +9,10, Substrat +9,448, Attika umlaufend OK +9,948 (Annahme); Liftschachtkopf OK +10,35 (Annahme). Kern: Stiegenhaus schematisch, Lift als Schacht/Zone K:LI.
12. Gelände: Netz oder Decke mit Neigung, OK an der Fassade −0,30, 2 % Gefälle von der Fassade weg (Grenzen Süd −0,46, West/Ost −0,54), Sockelabdichtung/Sockelprofil OK ±0,00, Eingänge Haustür Nord und Garage/Zugang auf Schwellenniveau −0,02 mit Entwässerungsrinne (Werte `build_plan.json → gelaende`). Gelände-Höhenbezug und Gefälle sind Annahmen: so kennzeichnen.
13. Nebengebäude (Garage 2 Plätze mit 2 Toren Nord, Müll-/Fahrradraum mit Tür West, Carport 4 Plätze offen) laut `build_plan.json → nebengebaeude` in eigenen Geschossen „Garage“, „Muell-Fahrradraum“, „Carport“ (nicht „EG …“), damit die Zählung EG/OG1/PH nicht verfälscht wird. Höhenlage Garage/Weg offen: melden.
14. Möbel (58 / 58 / 38) auf die Ebene „Möbel_Farbe“ laut `archicad/STIL_ENTWURF.md`; Stil (Schwarz-Weiß, Möbel farbig) erst nach dem Modellaufbau.

## Prüfungen nach jedem Geschoss und am Ende
- Elementanzahl in Archicad (Wände / Türen / Fenster / Zonen / Möbel): EG 28/26/21/26/58, OG1 28/25/21/26/58, PH 23/18/18/19/38, gesamt 79/69/60/71/154.
- Höhenstichproben nach Abschnitt 7/8 der Anleitung, insbesondere die geneigten Platten (Terrasse PH, Balkone: Werte an beiden Kanten), Belag-OKs (+6,168 / +3,07), lichte Höhe 2,61 und 2,566 m, Gelände −0,30 und 2 %, Schachtkopf +10,35.
- IFC-Export des Archicad-Modells (Geschosse EG/OG1/PH als IfcBuildingStorey, Zonen als IfcSpace, Wände als IfcWall; Geschossnamen unverändert), dann `python pruefung\vergleich_archicad_vs_raumliste.py <export.ifc>` ausführen (Skript nicht ändern). Erwartet: ALLES STIMMT. Bei Abweichung: Anzahl je Typ und Geschoss, ID und Ursache nennen.
- Zonenflächen mit `rect_netto` (IFC-Summen Whg 1–4 je 130,68 m², PH 216,32 m², Kern 103,10 m²) vergleichen; Abweichungen > ca. 1 % je Raum mit Ursache (Putz/Vorsatzschale, Wandscheibe PH Küche/Essen) melden.
- Kontrollvergleich: `ifc/wohnhaus.ifc` in Archicad öffnen (Lage, Höhen, geneigte Platten, Gelände) und Abweichungen notieren.

## Abschlussbericht (Deutsch, kurz)
Je Geschoss Elementanzahl soll/ist, Ergebnis des Vergleichsskripts, Ergebnis der Probewand (Referenzlinie, Kernlage), Höhenstichproben, verwendete und nicht verwendete Tapir-Befehle, manuell gelöste Schritte, offene Punkte aus Abschnitt 9 der Anleitung und alle Abweichungen. Nichts schönrechnen: was nicht geprüft wurde, ausdrücklich als ungeprüft bezeichnen.
````
