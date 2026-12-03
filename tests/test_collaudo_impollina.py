"""Collaudo simulato di Impollina: le regole attuali reggono e i difetti trovati restano documentati."""

import ast
import contextlib
import io
import unittest
from pathlib import Path

from scacchiera_quantica import brief_grafico as bg
from scacchiera_quantica import collaudo as cl
from scacchiera_quantica import gioco
from scacchiera_quantica import scacchiera as sq

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scacchiera_quantica" / "collaudo.py"
PARTITE = 300


class CollaudoImpollina(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.atlas = sq.load_atlas()
        cls.mazzo = gioco.deck(cls.atlas)

    def test_le_regole_attuali_non_chiudono_la_partita_in_anticipo(self):
        for n in (3, 4, 6):
            r = cl.collauda(cl.Config(giocatori=n), self.mazzo, PARTITE)
            self.assertEqual(r["fine_anticipata"], 0, n)
            self.assertEqual(r["turni_medi"], 4 * n, n)  # quattro giri completi

    def test_la_prima_stampa_aveva_il_difetto_del_controcampo(self):
        vecchie = {"controcampo_finito": "fine", "presenza_prima": True}
        r = cl.collauda(cl.Config(giocatori=6, **vecchie), self.mazzo, PARTITE)
        self.assertEqual(r["fine_anticipata"], 1)
        self.assertEqual(r["turni_medi"], len(self.mazzo["controcampo"]))
        self.assertEqual(r["vittorie"], 0)

    def test_il_regolamento_contiene_le_correzioni(self):
        head, body = gioco.render(self.atlas)
        for testo in (head + body, bg.brief(self.atlas)):
            piatto = " ".join(testo.split())
            self.assertIn("rimescolate le domande già lette", piatto)
            self.assertIn("Prima si controlla la vittoria. Poi ognuno sceglie", piatto)
            self.assertNotIn("quando un mazzo finisce", piatto)

    def test_stesso_seme_stesso_risultato(self):
        cfg = cl.Config(giocatori=4, tavolo="casuale")
        self.assertEqual(cl.collauda(cfg, self.mazzo, 100, seed=3), cl.collauda(cfg, self.mazzo, 100, seed=3))

    def test_il_livello_iniziale_delle_luci_viene_assorbito(self):
        esiti = [cl.collauda(cl.Config(giocatori=6, luci=l), self.mazzo, PARTITE) for l in (5, 4, 3)]
        self.assertEqual(esiti[0], esiti[1])
        self.assertEqual(esiti[1], esiti[2])

    def test_la_notte_regge_con_tre_quattro_e_sei_giocatori(self):
        vittorie = [cl.collauda_notte(cl.ConfigNotte(giocatori=n), self.mazzo, PARTITE)["vittorie"] for n in (3, 4, 6)]
        self.assertLess(max(vittorie) - min(vittorie), 0.2)
        for r in vittorie:
            self.assertGreater(r, 0.5)
            self.assertLess(r, 0.95)

    def test_nessuna_rete(self):
        vietati = {"socket", "urllib", "http", "requests", "subprocess", "threading", "asyncio"}
        tree = ast.parse(SCRIPT.read_text(encoding="utf-8"))
        moduli = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                moduli |= {a.name.split(".")[0] for a in node.names}
            elif isinstance(node, ast.ImportFrom) and node.module:
                moduli.add(node.module.split(".")[0])
        self.assertFalse(moduli & vietati)

    def test_cli(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(cl.main(["--partite", "20"]), 0)
        self.assertIn("regole attuali", out.getvalue())
        self.assertIn("La notte di Neo-Agorà", out.getvalue())


if __name__ == "__main__":
    unittest.main()
