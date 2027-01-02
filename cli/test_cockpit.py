import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path

import cockpit

WERTE = [
    "kaufpreis=250000", "objekt_wohnflaeche_qm=60", "miete_kaltmiete_monat=850",
    "darlehen1_summe=200000", "eigenkapital=70000", "airbnb_aktiv=on", "name=Test",
]


class CockpitCliTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.db = str(Path(tmp.name) / "test.db")
        original = cockpit.db.DB_PATH
        self.addCleanup(setattr, cockpit.db, "DB_PATH", original)

    def run_cli(self, *args):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = cockpit.main(["--db", self.db, *args])
        return code, out.getvalue(), err.getvalue()

    def test_gleiches_ergebnis_wie_web_app(self):
        code, out, _ = self.run_cli("calc", *WERTE, "--save", "--json")
        self.assertEqual(code, 0)
        cli = json.loads(out)
        form = {**cockpit.standardwerte(), **dict(w.split("=") for w in WERTE)}
        response = cockpit.web.app.test_client().post("/berechnen", data=form)
        web_id = int(response.headers["Location"].rsplit("/", 1)[1])
        web = cockpit.db.get_objekt(web_id)
        self.assertEqual(cli["ergebnisse"], web["ergebnisse"])
        self.assertEqual(cli["inputs"], web["inputs"])

    def test_speichern_anzeigen_loeschen(self):
        self.run_cli("calc", *WERTE, "--save")
        for args in (["list"], ["show", "1"], ["verlauf", "1"], ["vergleich", "1"]):
            self.assertEqual(self.run_cli(*args)[0], 0, args)
        self.assertEqual(self.run_cli("delete", "1")[0], 1)
        self.assertEqual(self.run_cli("delete", "1", "--yes")[0], 0)
        self.assertEqual(self.run_cli("show", "1")[0], 1)

    def test_ungueltige_eingaben(self):
        for wert in ("kaufpreiss=1", "kaufpreis=250.000", "kaufpreis=abc", "airbnb_aktiv=ja"):
            code, _, err = self.run_cli("calc", *WERTE, wert)
            self.assertEqual(code, 1, wert)
            self.assertIn("Fehler", err)


if __name__ == "__main__":
    unittest.main()
