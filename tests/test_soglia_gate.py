"""Soglia: il Canone Alpha non si legge senza proprietario o invito ospite valido."""
import hashlib
import os
import unittest
from unittest.mock import Mock, patch

import api.tarot_alpha as alpha
import tarocchi_web

INVITO = "synthetic-soglia-gate-invitation"
HASH = hashlib.sha256(INVITO.encode()).hexdigest()


class SogliaGate(unittest.TestCase):
    def setUp(self):
        self.web = tarocchi_web.app.test_client()
        self.reading = alpha.app.test_client()
        for p in (patch.object(alpha, "GUEST_INVITE_HASHES", frozenset({HASH})),
                  patch.dict(os.environ, {}, clear=True)):
            p.start()
            self.addCleanup(p.stop)

    # Catalogo e singole carte
    def test_catalogo_senza_credenziali_e_negato(self):
        r = self.web.get("/api/alpha")
        self.assertEqual(r.status_code, 401)
        self.assertNotIn("carte", r.get_json() or {})

    def test_collasso_senza_credenziali_e_negato(self):
        r = self.web.get("/api/alpha/collasso", query_string=dict(carta="x", asse="nord", polarita="luce"))
        self.assertEqual(r.status_code, 401)

    def test_catalogo_con_invito_valido_passa(self):
        r = self.web.get("/api/alpha", query_string={"invito": INVITO})
        self.assertEqual(r.status_code, 200)
        self.assertEqual(len(r.get_json()), 74)

    def test_catalogo_con_invito_errato_e_negato(self):
        r = self.web.get("/api/alpha", query_string={"invito": "sbagliato"})
        self.assertEqual(r.status_code, 401)

    # Lettura: nessun testo di canone senza accesso
    def test_lettura_senza_credenziali_non_restituisce_il_canone(self):
        r = self.reading.post("/api/tarocchi/alpha-leggi", json={"domanda": "prova", "numero_carte": 1})
        self.assertEqual(r.status_code, 401)
        self.assertNotIn("carte", r.get_json())
        self.assertNotIn("lettura", r.get_json())

    def test_lettura_con_invito_valido_passa(self):
        r = self.reading.post("/api/tarocchi/alpha-leggi", json={"domanda": "prova", "numero_carte": 1, "invito": INVITO})
        self.assertEqual(r.status_code, 200)
        self.assertIn("lettura", r.get_json())

    # Pagine: redirect alla Soglia, nessun contenuto
    def test_pagina_alpha_senza_credenziali_va_alla_soglia(self):
        for percorso in ("/alpha", "/alpha.html", "/tarocchi", "/tarocchi/", "/tarocchi-alpha.html",
                         "/tarocchi-manuale", "/tarocchi-manuale-alpha.html", "/lettura-tarocchi"):
            with self.subTest(percorso=percorso):
                r = self.web.get(percorso)
                self.assertEqual(r.status_code, 302)
                self.assertEqual(r.headers["Location"], "/soglia")

    def test_pagina_alpha_con_invito_valido_si_apre(self):
        r = self.web.get("/alpha", query_string={"invito": INVITO})
        self.assertEqual(r.status_code, 200)
        self.assertIn("no-store", r.headers["Cache-Control"])
        self.assertIn("noindex", r.headers["X-Robots-Tag"])

    def test_riservato_accetta_solo_le_pagine_alpha(self):
        self.assertEqual(self.web.get("/riservato/index.html", query_string={"invito": INVITO}).status_code, 404)
        self.assertEqual(self.web.get("/riservato/alpha.html", query_string={"invito": INVITO}).status_code, 200)
        self.assertEqual(self.web.get("/riservato/alpha.html").status_code, 302)

    # Proprietario: la sessione riconosciuta dal server apre il canone
    def test_proprietario_riconosciuto_dal_server_passa(self):
        with patch("soglia_gate.site_owner", return_value=True):
            self.assertEqual(self.web.get("/api/alpha").status_code, 200)
            self.assertEqual(self.web.get("/alpha").status_code, 200)

    def test_proprietario_riconosciuto_apre_la_lettura_senza_invito(self):
        with patch("site_owner_auth.site_owner", return_value=True), \
             patch.object(alpha, "_ai", Mock(return_value=(None, None))):
            r = self.reading.post("/api/tarocchi/alpha-leggi", json={"domanda": "prova", "numero_carte": 1})
        self.assertEqual(r.status_code, 200)


if __name__ == "__main__":
    unittest.main()
