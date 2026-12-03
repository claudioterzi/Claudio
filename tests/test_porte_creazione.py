"""Porte della Creazione: ogni invenzione del gioco può uscire nel mondo reale, senza rete."""

import ast
import io
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from scacchiera_quantica import porte
from scacchiera_quantica import scacchiera as sq

SCRIPT = Path(__file__).resolve().parents[1] / "scacchiera_quantica" / "porte.py"


class PorteCreazione(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.atlas = sq.load_atlas()

    def test_ogni_campo_ha_una_porta_e_un_timbro(self):
        self.assertEqual(set(porte.PORTA_DEL_CAMPO), set(self.atlas.campi))
        self.assertEqual(set(porte.TIMBRI), set(self.atlas.campi))
        self.assertTrue(set(porte.PORTA_DEL_CAMPO.values()) <= set(porte.PORTE))

    def test_una_invenzione_due_porte(self):
        inv = porte.invenzione(self.atlas, "MAT-18", "MEC-01")
        self.assertEqual(inv["frase"], "Ricette che generano composizioni sonore attraverso il movimento")
        self.assertEqual(inv["porte_naturali"], ["cucina", "canzone"])

    def test_carte_non_valide(self):
        with self.assertRaises(SystemExit):
            porte.invenzione(self.atlas, "MAT-17", "MEC-17")  # stesso campo
        with self.assertRaises(SystemExit):
            porte.invenzione(self.atlas, "MEC-01", "MAT-18")  # ordine sbagliato
        with self.assertRaises(SystemExit):
            porte.invenzione(self.atlas, "MAT-99", "MEC-01")

    def test_ogni_porta_produce_un_kit_onesto(self):
        inv = porte.invenzione(self.atlas, "MAT-04", "MEC-01")
        for chiave in porte.PORTE:
            testo = porte.kit(inv, chiave)
            self.assertIn(inv["frase"], testo)
            self.assertIn("Regole oneste", testo)
            self.assertIn("scacchiera.py seme", testo)

    def test_kit_cucina_e_canzone(self):
        inv = porte.invenzione(self.atlas, "MAT-18", "MEC-01")
        cucina = porte.kit(inv, "cucina")
        self.assertIn("Apri il frigo", cucina)
        self.assertIn("allergie", cucina)
        stile = porte.stile_suno(inv, "synthwave pop")
        self.assertLessEqual(len(stile), 1000)
        self.assertIn("kitchen percussion", stile)
        self.assertIn(stile, porte.kit(inv, "canzone"))

    def test_cli(self):
        out = io.StringIO()
        with redirect_stdout(out):
            self.assertEqual(porte.main(["MAT-18", "MEC-01", "--porta", "cucina"]), 0)
        self.assertIn("Porta Cucina", out.getvalue())
        self.assertNotIn("Porta Canzone", out.getvalue())

    def test_nessuna_rete(self):
        vietati = {"socket", "urllib", "http", "requests", "subprocess", "threading", "asyncio"}
        moduli = set()
        for node in ast.walk(ast.parse(SCRIPT.read_text(encoding="utf-8"))):
            if isinstance(node, ast.Import):
                moduli |= {a.name.split(".")[0] for a in node.names}
            elif isinstance(node, ast.ImportFrom) and node.module:
                moduli.add(node.module.split(".")[0])
        self.assertFalse(moduli & vietati)


if __name__ == "__main__":
    unittest.main()
