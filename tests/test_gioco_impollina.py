"""Impollina: il mazzo del gioco da tavolo nasce dall'atlante e l'esempio rispetta le regole."""

import ast
import tempfile
import unittest
from pathlib import Path

from scacchiera_quantica import brief_grafico as bg
from scacchiera_quantica import gioco
from scacchiera_quantica import scacchiera as sq

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scacchiera_quantica" / "gioco.py"


class GiocoImpollina(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.atlas = sq.load_atlas()
        cls.deck = gioco.deck(cls.atlas)

    def test_il_mazzo_coincide_con_l_atlante(self):
        n_materie = sum(len(s["materie"]) for s in self.atlas.campi.values())
        n_meccanismi = sum(len(s["meccanismi"]) for s in self.atlas.campi.values())
        self.assertEqual(len(self.deck["materie"]), n_materie)
        self.assertEqual(len(self.deck["meccanismi"]), n_meccanismi)
        self.assertEqual(len(self.deck["controcampo"]), 12)
        for c in self.deck["materie"] + self.deck["meccanismi"]:
            self.assertIn(c["famiglia"], gioco.FAMIGLIE)
            self.assertIn(c["pallini"], (1, 2, 3))

    def test_ogni_voce_della_tabella_si_puo_giocare(self):
        for voce in self.atlas.tabella:
            gioco.find_card(self.deck["materie"], voce["campo_materia"], voce["materia"])
            gioco.find_card(self.deck["meccanismi"], voce["campo_meccanismo"], voce["meccanismo"])

    def test_l_esempio_rispetta_le_regole(self):
        famiglie = set()
        for territorio, coppie in gioco.ESEMPIO.items():
            self.assertIn(territorio, gioco.TERRITORI)
            for cm, m, ck, k in coppie:
                a = gioco.find_card(self.deck["materie"], cm, m)
                b = gioco.find_card(self.deck["meccanismi"], ck, k)
                self.assertNotEqual(a["campo"], b["campo"])
                famiglie |= {a["famiglia"], b["famiglia"]}
                if territorio == "CANTIERE":
                    self.assertTrue(gioco.entra_in_cantiere(a, b))
        self.assertEqual(famiglie, set(gioco.FAMIGLIE))  # la didascalia lo dichiara
        self.assertIn(gioco.DOMANDA_ESEMPIO, gioco.CONTROCAMPO)

    def test_regola_del_cantiere_equivale_alla_fattibilita(self):
        for soglia in (1, 2, 3):
            for complessita in (1, 2, 3):
                t = sq.Transfer("a", "x", soglia, "b", "che y", complessita)
                regola = gioco.entra_in_cantiere({"pallini": soglia}, {"pallini": complessita})
                self.assertEqual(regola, t.fattibilita >= 0.5)

    def test_pagina_senza_script(self):
        head, body = gioco.render(self.atlas)
        pagina = head + body
        self.assertNotIn("<script", pagina)
        for nome in gioco.TERRITORI:
            self.assertIn(nome.capitalize(), pagina)
        self.assertEqual(pagina.count('class="card"'), 44 + 44)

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

    def test_cli_scrive_il_kit(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "kit.html"
            self.assertEqual(gioco.main(["--out", str(out)]), 0)
            testo = out.read_text(encoding="utf-8")
            self.assertTrue(testo.startswith("<!doctype html>"))
            self.assertIn("<title>Il gioco Impollina</title>", testo)


class BriefGrafico(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.atlas = sq.load_atlas()

    def test_il_brief_nel_repository_e_aggiornato(self):
        self.assertEqual(bg.BRIEF.read_text(encoding="utf-8"), bg.brief(self.atlas))

    def test_ogni_carta_compare_nel_brief_con_un_codice_unico(self):
        testo = bg.brief(self.atlas)
        carte = bg.carte(self.atlas)
        codici = [c["codice"] for lista in carte.values() for c in lista]
        self.assertEqual(len(codici), len(set(codici)))
        self.assertEqual(len(codici), 100)
        for c in carte["materia"] + carte["meccanismo"]:
            self.assertIn(f"| {c['codice']} | {c['campo']} | {c['famiglia']} | {c['testo_stampato']} |", testo)
        for c in carte["controcampo"]:
            self.assertIn(c["testo"], testo)

    def test_stile_completo(self):
        self.assertEqual(set(bg.FAMIGLIE_NEON), set(gioco.FAMIGLIE))
        self.assertEqual(set(bg.DISTRETTI), set(gioco.TERRITORI))
        self.assertEqual(set(bg.GLIFI), set(self.atlas.campi))
        self.assertEqual(set(bg.PROMPT_DISTRETTI), set(gioco.TERRITORI))
        self.assertEqual(set(bg.PROMPT_MOTIVI), set(gioco.FAMIGLIE))

    def test_dati_json_serializzabili(self):
        import json
        d = json.loads(json.dumps(bg.dati(self.atlas), ensure_ascii=False))
        self.assertEqual(len(d["carte"]["materia"]), 44)
        self.assertEqual(len(d["territori"]), 6)


if __name__ == "__main__":
    unittest.main()
