# Fragen an den Statiker (Tragwerksplaner)

Vorbemessung St. Veit an der Glan – Entwurfsstand v2, 2026-11-29. Rechnerische Basis jeweils aus `tragwerk.md` / `tragwerk.json` (Näherungen, Annahmen [A], Platzhalter). Prio: K = kritisch, W = wichtig, N = normal.

## kritisch (Entwurf/Planung hängt davon ab)

| Nr. | Bezug | Frage | Rechnerische Basis (Vorbemessung) |
|---|---|---|---|
| 1 | PH Südfront West (Glasfront) | Wie wird die 10,8 m weit gespannte Glasfront (Öffnungsanteil ≥ 84 %) getragen: Randüberzug im Attikaquerschnitt 25/78 cm oder Stützen in den 0,4-m-Pfeilern x ≈ 2,0/8,0 (Punktlast auf Terrassendecke)? Welche Durchbiegungsgrenze gilt für die Verglasung? | M_Ed 562 kNm, V_Ed 208 kN, Näherung w_qp = 44.8 mm (l/241); Variante Stützen: R = 165/191 kN |
| 2 | OG1/PH Lastversatz Südwand Ost | Die PH-Südwand (y = 2,2, x 15–26, Fenster bis 2,8 m) steht 2,2 m innerhalb der OG1-Südwand auf der Terrassendecke. Wandscheibe auf OG1-Wänden x = 15/20,5/26 (Stabwerkmodell) oder Planung bittet um Wandversatz? Fenster F-PH-13 liegt über dem Auflager x = 20,5. | w_Ed ≈ 50.8 kN/m; Mindest-Wandträger 20/118 cm: M_Stütz 192 kNm, V_Ed 174 kN > V_Rd,c 73 kN (Bügel) |
| 3 | PH Küche/Arbeiten | Tragende Wand x = 5,5 beginnt im PH erst bei y = 9 (OG1/EG: ab y = 7,8). Lücke in der Auflagerlinie über der Küche: deckengleicher Unterzug oder Wand verlängern (Planänderung)? | Lücke 2.5 m: M_Ed 69.0 kNm, V_Ed 95.1 kN > V_Rd,c 82.2 kN |
| 4 | Balkone OG1 | Isokorb Typ K: Tragfähigkeit (m_Rd, v_Rd), Dehnfugenabstand bei 11 m Breite, Überhöhung/Verdrehung des Anschlusses, Rückverankerung der Zugstäbe in der 28-cm-Decke, Geländeranschluss und Brandschutz? | m_Ed 38.3 kNm/m, v_Ed 33.4 kN/m, Zug 273 kN/m; Kippsicherheit 5.6; w Kragende 5.8 mm (l/380) ohne Isokorb-Verdrehung |
| 5 | Gründung/Baugrund | Welche Bodenkennwerte, welcher Grundwasserstand (Glantal, HQ-Bereich) und welche Gründungsart (Platte ohne/mit Bodenverbesserung) sind nach Baugrundgutachten anzusetzen? Frostschürze unterbricht die XPS-Dämmung (Wärmebrücke). | σ_k 57 kN/m² (σ_d 78), Setzung 13–34 mm (Es 50–20 MN/m²), Platzhalter σ_R,d 250 |
| 6 | Liftgrube | Liftgrube -1,50 m (UK -1,90): weiße Wanne mit Auftriebssicherung? Pufferlasten, Schachtgrubenwände und Anschluss an Bodenplatte (Grube 1,34 m unter Plattenunterkante). | Auftrieb Grube bei GW −0,5 m: nicht erfüllt (15.4 > 9.9 kN/m²) |
| 7 | Aussteifung/Erdbeben | Erdbebenzone, Baugrundklasse, Verhaltensbeiwert und Duktilitätsklasse für St. Veit a. d. Glan? Reicht die Aussteifung durch Wandscheiben/Kern (Wände überwiegend unbewehrt gerechnet) und ist die Torsion im PH (Steifigkeitsmitte versetzt) zu berücksichtigen? | Platzhalter agR 1,0 m/s²: F_b ≈ 2985 kN (Wind nur 250 kN); PH e_x 1.33 m, e_y -1.28 m; τ_EQ 0,27 N/mm² |

## wichtig

| Nr. | Bezug | Frage | Rechnerische Basis (Vorbemessung) |
|---|---|---|---|
| 8 | Außenwände EG/OG1/PH | Wird die 20-cm-Tragschale mit Öffnungsanteil bis 86 % (Eckverglasung 5,5 m) als tragend akzeptiert? Sturzhöhe 0,5 m inkl. Decke reicht rechnerisch nicht für Querkraft: Bügelsturz, höheres Sturzband oder Stahlbetonstützen/Eckpfeiler? | 11 Eckverglasungen: M_Ed bis 152.2 kNm, V_Ed > V_Rd,c; Eckpfeiler 0,4 m: Ausnutzung bis 49 % (unbewehrt) |
| 9 | Türen in tragenden Wänden | Sturz über Türen = Wand über Öffnung (0,52 m) + Decke; Öffnung 2,4 m im PH (T-PH-06, Wand y = 6,5, x 3,0–5,4) mit Sturz 20/80 cm und Bügel ok? Pfeiler 0,15–0,30 m neben Lifttüren/Wohnungstüren (Wandecken) konstruktiv? | 29 Türöffnungen in tragenden Wänden, alle ≤ 0,7 cm²/Sturz außer T-PH-06 (2.1 cm², V_Ed 89.7 kN > 53.7 kN) |
| 10 | Deckenstärke 28 cm | Ist 28 cm (mit Trennwänden und Gründach) ausreichend, oder 30 cm im 5,5 × 6,5-m-Feld? Feldmomente werden von der Mindestbewehrung bestimmt, Stützmomente und Durchbiegung maßgebend. | max. h_erf nach l/d 24 cm (ρ = 0,5 %); größte Näherung w_qp 3.5 mm; Mindest-As 3,7 cm²/m |
| 11 | Lastannahmen | Schneelast (Platzhalter sk = 2,0 kN/m²), Verwehung auf der PH-Terrasse (mittel 3,2 kN/m²), Wind, PV-Auflast und Nutzlast Technik (5,0 kN/m²) bitte bestätigen. Trennwandzuschlag aus Wandlage (1,5 kN/m² Wandfläche) ok? | q_d Terrasse 19,6, Wohnen 15,2, Dach 15,0 kN/m² |
| 12 | Stiegenhaus/Kern | Treppenläufe/Podeste (in raumliste nicht definiert): Treppenauge, Lagerung, Tronsole; Deckenaussparungen Installationsschacht (2,0 × 1,5 m) und Technik (Aufstellflächen)? | Lauf d = 20 cm, M_Ed 20.4 kNm/m, As 2.9 cm²/m [A] |
| 13 | Liftüberfahrt | Lieferantendaten: Überfahrtshöhe, Schienenlasten, Aufhängung, Schachtkopf-Decke. Schachtkopf OK 10,00 (rechnerisch 0,90 m über Dach, 0,05 m über Attika) – Gebäudehöhe/Dachrand klären. | Schachtwand PH-Boden bis UK Schachtdecke 3,80 m, Aussteifung durch Dachdecke 9,10 |
| 14 | Bodenplatte | Plattendicke 40 cm bei 5,5 m Wandabstand: Schub an den Wandlinien, Bettungsmodul, Fugenplan WU-Konzept, Rissbreitenbegrenzung. | p_net 59.5 kN/m², M_Ed 150 kNm/m, As 10.6 cm²/m, V_Ed 164 kN/m vs V_Rd,c 153 kN/m |
| 15 | Auflagerlücken Flur | Auflagerlinien x = 5,5 / 20,5 sind im Flurbereich (y 6,5–7,8, 1,3 m) unterbrochen: deckengleicher Randstreifen 60 cm mit Zulagen ok? | EG: M_Ed 27.0 kNm, V_Ed 63.5 kN ≈ V_Rd,c 74.0 kN |

## normal

| Nr. | Bezug | Frage | Rechnerische Basis (Vorbemessung) |
|---|---|---|---|
| 16 | Brand-/Schallschutz | Betondeckung/Achsabstand für R 60/R 90 (Gebäudeklasse offen), Isokorb-Brandschutz, Körperschallentkopplung Aufzug/Treppe, Kernwände 25 cm. | Wanddicken 20/25 cm Stahlbeton |
| 17 | Dach/Attika | Gründach-/PV-Auflast, Windsog Dach, Attika d = 25 cm (H 0,50) im Überzug, Notüberläufe, Absturzsicherung, Anschlusshöhe ≥ 15 cm. | g_Dach 9,3 kN/m² |
| 18 | EG-Terrasse auf Gelände | Terrassen B-EG-1/-2 (Belag −0,03) sind nicht tragend: Frostschutz/Fundierung unter der Balkonstütze entfällt? Setzungsverträglichkeit zur Frostschürze. | raumliste: auf_gelaende |
| 19 | Ausführung | Ortbeton oder Elementdecken/Halbfertigteile? Bauphasen-Aussteifung, Sichtbeton/Schallschutz an Wohnungstrennwänden. | offen |

## Nötige Eingangsdaten (von Planung/Bauherr/Gutachter)

* Baugrundgutachten: Bodenschichten, Grundwasser (HQ-Bereich Glan), Frosttiefe, Sohlwiderstand/Steifemodul, Radon.
* Lastannahmen: Schneelastzone, Windzone, Erdbebenzone/Baugrundklasse (St. Veit an der Glan), Nutzlasten Technikräume, PV/Gründach-Auflast.
* Hersteller: Aufzug (Überfahrt, Grube, Schienen-/Pufferlasten), Isokorb-Typ, Glasfront (zulässige Durchbiegung), Treppenlager (Tronsole).
* Planung: Türhöhe (angesetzt 2,10 m), Treppen-/Deckenaussparungen, Position PH-Wand x = 5,5 (Lücke y 6,5–9), Wandversatz PH-Südwand, Attika-/Dachranddetail.
