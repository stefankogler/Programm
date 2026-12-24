// Inhalt des Portfolios. Leere Bildfelder ("") erscheinen als beschrifteter Platzhalter.
// Bildpfade relativ zu diesem Ordner, z. B. "bilder/01/grundriss_eg.svg".
window.PORTFOLIO = {
  name: "Vorname Nachname",
  untertitel: "Architekturportfolio · Ausgewählte Arbeiten",
  jahr: "2026",
  kontakt: ["E-Mail", "Telefon", "Ort"],
  titelbild: "",
  profil: "",                       // 3–4 Sätze
  ausbildung: [["Zeitraum", "Ausbildung"]],
  praxis: [["Zeitraum", "Tätigkeit"]],
  werkzeuge: ["Software"],
  projekte: [
    { titel: "Projekttitel", lva: "Lehrveranstaltung / Betreuung", semester: "Semester", ort: "Ort", team: "Einzel- oder Gruppenarbeit, eigener Anteil",
      text: "",                     // 60–90 Wörter: Aufgabe, Idee, Lösung
      hero: "", lageplan: "", konzept: "", grundriss1: "", grundriss2: "", schnitt: "", ansicht: "", detail: "" }
  ]
};
