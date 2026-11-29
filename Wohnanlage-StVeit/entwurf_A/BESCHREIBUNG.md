# Variante A „Zentralkern optimiert" – Mehrparteienhaus St. Veit an der Glan

Baukörper 26 × 13 m, 3 Geschosse à 3,00 m (EG 2 Whg, 1.OG 2 Whg, Penthouse 1 Whg, PH-Rücksprung Süd 2,2 m). BGF 338 + 338 + 280,8 = 956,8 m², GFZ 0,478 (unverändert). Dateien: `gen_entwurf.py` (Raum-, Tür-, Fensterliste, Möblierung, Prüfung), `EG/OG1/PH .svg/.png`, `raumliste.json`, `pruefung.md`.

## Entwurfsidee
Der 4 m breite Kern (x 11–15) bleibt mittig und trägt alles Gemeinsame: Stiegenhaus 26 m² (Haustür Nord, Nordfenster), Lift 2,0 × 2,5 m mit Tür zum Podest, Technik 5 m² und Haustechnik/Abstell 16 m² (innenliegend, Südseite des Kerns). Jede Wohnung hat **eine** Tür zum Stiegenhaus, die direkt in einen kurzen Flur (10,4 m² = 7,3 %) führt. Dieser Flur verteilt an alle Zimmer: Wohnküche, Kind 1, Kind 2, Eltern, Bad 2. Kein Schlafraum liegt hinter Küche oder Bad. Die Eltern-Suite (Eltern 23,4 + Ankleide 5,4 + Bad 8,1 m²) liegt im Nordwesten (Ost-Whg gespiegelt), die Wohnküche (48,8 m²) im Südwesten mit Eckverglasung Süd + Gibel und Hebeschiebetür auf Terrasse (EG) bzw. Balkon (1.OG, 2,2 m tief, auskragend). Die rechte Wohnung ist die exakte Spiegelung.

**Penthouse:** Der Lift öffnet in eine private Diele (6 m²), die Wohnungstür liegt zwischen Stiegenhaus-Abschluss und Diele; es gibt keinen zweiten Eingang. Von der Diele aus führt je eine Tür in die beiden Hälften: West = Wohnen (Wohn-/Essküche 74,8 m² mit Eckverglasung SW, Arbeiten, Gästebad, Bibliothek), Ost = Schlafen (Eltern-Suite, Gast, Kind 1, Kind 2, Bad 2, HWR), Flur 10,4 m². Dachterrasse über der gesamten Südseite (Dach 1.OG).

## Flächen (Rechteckmaße bis Wandachse, Konvention wie gen2.py; keine Nettoflächen)
| Einheit | Wohnnutzfläche | Wohnküche | Flur/Diele | Schlaf-/Kinderräume |
|---|---|---|---|---|
| Whg 1–4 (je) | 143,0 m² | 48,8 | 10,4 (7,3 %) | Eltern 23,4 · Kind 1 22,8 · Kind 2 18,2 |
| Penthouse | 243,6 m² (Soll 235 ± 5 % = 223–247) | 74,8 | 16,4 (6,7 %) | Eltern 23,4 · Gast 18,2 · Kind 1 19,3 · Kind 2 15,0 |
| Kern je Geschoss | Stiegenhaus 26,0 · Lift 5,0 · Technik 5,0 · Haustechnik 16,0 (nicht WNF; PH: Stiegenhaus 20, Technik 8,6, Schacht 3,6) | | | |

Sonstige Räume Whg: Ankleide 5,4, Bad Eltern 8,1, Bad 2/HWR 6,0 m². Außenflächen (nicht in BGF): Terrasse/Balkon je Whg 24,2 m², Dachterrasse PH 57,2 m².

## Wände / Tragwerk
Außenwand 38 cm; Kernwände x = 11/15 und Kernquerwände 25 cm; tragende Innenwände x = 7,5 und 18,5 mit 20 cm (EG, 1.OG, PH übereinander, Öffnung im Flur = Sturz/Unterzug); alle übrigen Wände 11,5 cm nichttragend. PH-Wohnküche West hat keine Wand bei x = 7,5: **Annahme** Unterzug + Stahlstütze bei (7,5 / 5,5) über der Wand darunter.

## Lichtverhältnisse
Alle Wohnungen sind mehrseitig belichtet (Süd + West/Ost + Nord). Die Wohnküche hat ca. 55 % Rohbauöffnung (Annahme Höhen: Fenster 1,5 m, Fenstertür 2,2 m, Eckverglasung 2,4 m). Schlaf-/Kinderzimmer min. 14 % (Prüfung ≥ 12 %, **Annahme** sinngemäß OIB-RL 3, vom Planverfasser zu bestätigen). Eltern- und Kinder-2-Zimmer sowie Eltern-Bad mit Nordlicht, alle Bäder haben ein Außenfenster (Bad 2 Whg Gibelfenster, PH Bad 2 Süd).

## Vorteile
- kurze, hierarchiefreie Erschließung, Flur < 8 %; alle Schlafräume direkt vom Flur; barrierefreie Türen (≥ 0,90 m, Bäder 0,80 m)
- großes Wohn-/Essküchen-Herz mit Süd-/Gibelverglasung, Eltern-Suite komplett
- einfacher, stapelbarer Rohbau (Kern + 2 tragende Achsen), Nassräume vertikal übereinander
- Penthouse mit einem privaten Eingang, beide Hälften innen verbunden

## Nachteile / offene Punkte
- Kern verbraucht mittig 52 m² je Geschoss und trennt PH-Hälften nur durch die schmale Diele
- Haustechnik 16 m² in der Südfassade des Kerns (keine Wohnnutzung der Südseite dort); kein eigener Abstellraum je Whg (nur Ankleide/HWR; Abstellräume im Kern wären zu ergänzen)
- Kind 1 (22,8 m²) und PH-Wohnküche (74,8 m²) sehr groß, Eltern-Zimmer nur Nordfenster
- Bad 2/HWR (6 m²) knapp bemessen; Waschmaschine im Bad
- Annahmen: Stiegenhaus-Treppe nur schematisch (U-Lauf, 17 Steigungen, Lage nicht nachgewiesen); Lift 2,0 × 2,5 m Schacht; Balkon auskragend/auf Stützen; Brandschutz, Schallschutz, Statik, Barrierefreiheit-Wendekreise nicht nachgewiesen.
