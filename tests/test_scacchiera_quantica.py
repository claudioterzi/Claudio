"""Scacchiera Quantica v2: il motore resta locale, riproducibile e onesto sui propri numeri."""

import ast
import json
import random
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from scacchiera_quantica import scacchiera as sq

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scacchiera_quantica" / "scacchiera.py"

V1_MEMORY = {
    "version": 1,
    "seeds": [
        {"text": "un'intelligenza artificiale che crea senza uno scopo assegnato", "territory": "GENESI",
         "source": "utente", "created_at": "2026-12-03T10:26:16.251919+00:00"},
        {"text": "un essere umano che esplora mondi impossibili", "territory": "GENESI",
         "source": "utente", "created_at": "2026-12-03T10:26:16.321648+00:00"},
    ],
    "ideas": [{
        "title": "Intelligenza / Essere — variazione 1",
        "concept": "Combinare i due semi attraverso un rituale civico.",
        "territories": ["GENESI", "CONVERGENZA", "CONTROCAMPO"],
        "disciplines": ["architettura", "musica"],
        "scores": {"novita": 0.81, "fattibilita": 0.39, "valore_umano": 0.74, "robustezza": 0.6},
        "risks": ["associazione superficiale"],
        "next_step": "Intervistare una persona scettica.",
        "id": "7a29e18946dc",
        "created_at": "2026-12-03T10:26:16.388344+00:00",
    }],
    "events": [],
}


class Base(unittest.TestCase):
    def setUp(self):
        self.atlas = sq.load_atlas()
        self.data = sq.empty_memory()
        self.tmp = tempfile.TemporaryDirectory()
        self.memory = Path(self.tmp.name) / "memory.json"

    def tearDown(self):
        self.tmp.cleanup()

    def run_cli(self, *args):
        return subprocess.run([sys.executable, str(SCRIPT), "--memoria", str(self.memory), *args],
                              capture_output=True, text=True, check=True).stdout


class TestTrasparenza(Base):
    def test_nessuna_rete_e_nessun_processo_in_background(self):
        tree = ast.parse(SCRIPT.read_text(encoding="utf-8"))
        imported = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                imported |= {a.name.split(".")[0] for a in node.names}
            elif isinstance(node, ast.ImportFrom):
                imported.add((node.module or "").split(".")[0])
        vietati = {"socket", "urllib", "http", "requests", "httpx", "subprocess", "threading",
                   "multiprocessing", "asyncio", "sched"}
        self.assertFalse(imported & vietati, imported & vietati)

    def test_atlante_valido(self):
        self.assertGreaterEqual(len(self.atlas.campi), 20)
        self.assertEqual(len(self.atlas.casella_3), 8)
        self.assertEqual(len(self.atlas.tabella), 8)


class TestImpollinazione(Base):
    def test_il_motore_ritrova_tutta_la_tabella_curata(self):
        rows = sq.table_check(self.atlas)
        self.assertTrue(all(r["ritrovata"] for r in rows), [r["coppia"] for r in rows if not r["ritrovata"]])
        self.assertTrue(all(r["altre_proposte"] for r in rows))

    def test_abiti_e_musica(self):
        frasi = {t.frase for t in sq.transfers(self.atlas, "moda", "musica")}
        self.assertIn("Abiti che generano composizioni sonore attraverso il movimento", frasi)

    def test_impollinazione_riproducibile_e_senza_doppioni(self):
        a, _ = sq.pollinate(self.atlas, self.data, random.Random(1), campi=["moda", "musica"], count=4)
        b, _ = sq.pollinate(self.atlas, sq.empty_memory(), random.Random(1), campi=["moda", "musica"], count=4)
        self.assertEqual([i["id"] for i in a], [i["id"] for i in b])
        added, _ = sq.add_ideas(self.data, a)
        self.assertEqual(len(added), 4)
        again, _ = sq.pollinate(self.atlas, self.data, random.Random(1), campi=["moda", "musica"], count=8)
        self.assertEqual(len(again), 4, "restano solo le 4 combinazioni non ancora in memoria")
        self.assertFalse({i["id"] for i in again} & {i["id"] for i in a})

    def test_impollinazione_tra_due_idee_registra_i_genitori(self):
        _, curate = sq.curated_example(self.atlas)
        sq.add_ideas(self.data, curate)
        museo, sinfonia = curate[0], curate[3]
        ideas, info = sq.pollinate(self.atlas, self.data, random.Random(3),
                                   refs=[museo["id"][:6], sinfonia["id"][:6]], count=3)
        self.assertEqual(len(ideas), 3)
        for i in ideas:
            self.assertEqual(i["parents"], [museo["id"], sinfonia["id"]])
            self.assertIn("CONVERGENZA", i["territories"])
        self.assertEqual(info["modo"], "idee")

    def test_stime_spiegate_e_valore_umano_non_inventato(self):
        ideas, _ = sq.pollinate(self.atlas, self.data, random.Random(0), campi=["cucina", "astronomia"], count=2)
        for i in ideas:
            self.assertEqual(i["score_status"], "IPOTESI")
            self.assertNotIn("valore_umano", i["scores"])
            self.assertIn("persona", i["score_basis"]["valore_umano"])
            self.assertTrue(0.0 <= i["scores"]["novita"] <= 1.0)
            self.assertTrue(0.0 <= i["scores"]["fattibilita"] <= 1.0)


class TestMotoreEsponenziale(Base):
    def test_casella_4_come_nel_messaggio(self):
        sim = sq.simulate(self.atlas, 4, random.Random(42))
        quarta = sim["caselle"][3]
        self.assertEqual(quarta["teoriche"], 16)
        self.assertEqual(quarta["cumulativo_teorico"], 30)

    def test_la_realta_non_supera_ne_la_teoria_ne_il_tetto(self):
        sim = sq.simulate(self.atlas, 14, random.Random(42))
        for r in sim["caselle"]:
            self.assertLessEqual(r["cumulativo_unico"], r["cumulativo_teorico"])
            self.assertLessEqual(r["cumulativo_unico"], sim["tetto_combinatorio"])
            self.assertEqual(r["generate"], r["nuove_uniche"] + r["doppioni"])
        self.assertEqual(sim["tetto_combinatorio"], sq.combinatorial_ceiling(self.atlas))
        self.assertGreater(2 ** (sim["casella_di_saturazione"] + 1) - 2, sim["tetto_combinatorio"])

    def test_simulazione_riproducibile(self):
        self.assertEqual(sq.simulate(self.atlas, 8, random.Random(7)), sq.simulate(self.atlas, 8, random.Random(7)))


class TestEvolutivoEControcampo(Base):
    def test_impara_solo_da_valutazioni_umane_e_mai_a_zero(self):
        ideas, _ = sq.pollinate(self.atlas, self.data, random.Random(0), campi=["moda", "musica"], count=2)
        sq.add_ideas(self.data, ideas)
        self.assertEqual(sq.learned_weights(self.data), {})
        ideas[0]["evaluations"].append({"esito": "fallita"})
        learned = sq.learned_weights(self.data)
        self.assertEqual(learned["moda"]["media"], 0.0)
        self.assertEqual(sq.selection_weight("moda", learned), 0.5)
        self.assertEqual(sq.selection_weight("cucina", learned), 1.0)

    def test_quota_esplorativa_sceglie_i_campi_meno_usati(self):
        ideas, _ = sq.pollinate(self.atlas, self.data, random.Random(0), campi=["moda", "musica"], count=8)
        sq.add_ideas(self.data, ideas)
        a, b, modo = sq.evolutionary_pick(self.atlas, self.data, random.Random(0), quota=1.0)
        self.assertEqual(modo, "esplorazione")
        self.assertNotIn(a, {"moda", "musica"})
        self.assertNotEqual(self.atlas.famiglia(a), self.atlas.famiglia(b))

    def test_controcampo_segnala_assenza_di_non_necessario_e_di_verifiche(self):
        ideas, _ = sq.pollinate(self.atlas, self.data, random.Random(0), campi=["moda", "musica"], count=3)
        sq.add_ideas(self.data, ideas)
        stati = {s["segnale"]: s["stato"] for s in sq.audit(self.atlas, self.data)}
        self.assertEqual(stati["NON NECESSARIO"], "ATTENZIONE")
        self.assertEqual(stati["verifica umana"], "ATTENZIONE")
        self.assertEqual(stati["monocultura"], "ATTENZIONE")


class TestNeuroImmersione(Base):
    def test_giordano_bruno_curato(self):
        esp = sq.explore(self.atlas, "giordano  BRUNO")
        self.assertEqual([d["campo"] for d in esp["direzioni"]],
                         ["astronomia", "storia", "filosofia", "realtà virtuale"])
        self.assertIn("cosmologia contemporanea", esp["creazione"]["titolo"])

    def test_ingresso_generico_dichiara_la_fonte(self):
        esp = sq.explore(self.atlas, "Ipazia di Alessandria")
        self.assertEqual(len(esp["direzioni"]), 4)
        self.assertIn("fonti verificate", esp["fonte"])
        self.assertEqual(esp, sq.explore(self.atlas, "Ipazia di Alessandria"))

    def test_altrove_esce_dalle_direzioni_proposte(self):
        esp = sq.explore(self.atlas, "Giordano Bruno")
        salto = sq.elsewhere(self.atlas, self.data, esp)
        self.assertNotIn(salto["campo"], {d["campo"] for d in esp["direzioni"]})


class TestCli(Base):
    def test_percorso_completo_e_dimentica(self):
        self.run_cli("esempio")
        self.run_cli("esempio")  # idempotente
        data = json.loads(self.memory.read_text(encoding="utf-8"))
        self.assertEqual(len(data["seeds"]), 2)
        self.assertEqual(len(data["ideas"]), 8)
        self.run_cli("sintetizza", "--count", "4")
        self.run_cli("esplora", "Giordano Bruno", "--approfondisci", "storia")
        out = self.run_cli("esplora", "Giordano Bruno", "--rifiuta")
        self.assertIn("non insiste", out)
        out = self.run_cli("esplora", "Giordano Bruno")
        self.assertIn("non vengono riproposti", out)
        data = json.loads(self.memory.read_text(encoding="utf-8"))
        self.assertEqual(len(data["paths"]), 2)
        idea = next(i for i in data["ideas"] if i["origin"] == "motore")
        self.run_cli("valuta", idea["id"][:8], "--esito", "parziale", "--nota", "prova")
        self.run_cli("libera", idea["id"][:8])
        self.run_cli("cantiere", idea["id"][:8])
        self.run_cli("dimentica")
        data = json.loads(self.memory.read_text(encoding="utf-8"))
        self.assertEqual(data["paths"], [])
        stored = next(i for i in data["ideas"] if i["id"] == idea["id"])
        self.assertEqual(stored["evaluations"][0]["epistemic"], "FATTO")
        self.assertTrue({"NON NECESSARIO", "CANTIERE"} <= set(stored["territories"]))
        self.assertIn("SIMULAZIONE", self.run_cli("simula"))

    def test_migrazione_v1_conserva_id_e_dichiara_punteggi_casuali(self):
        self.memory.write_text(json.dumps(V1_MEMORY), encoding="utf-8")
        out = self.run_cli("controcampo")
        self.assertIn("punteggi casuali v1", out)
        data = json.loads(self.memory.read_text(encoding="utf-8"))
        self.assertEqual(data["version"], 2)
        self.assertEqual(data["ideas"][0]["id"], "7a29e18946dc")
        self.assertEqual(data["ideas"][0]["score_status"], "CASUALE_V1")
        self.assertEqual(data["ideas"][0]["scores"]["novita"], 0.81)


if __name__ == "__main__":
    unittest.main()
