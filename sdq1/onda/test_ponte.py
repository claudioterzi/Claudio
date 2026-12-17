"""
Test del ponte Telegram ↔ motore autonomo. Senza Redis (FakeRedis) e senza
Telegram reale (l'invio degrada in silenzio). Verifica il parsing delle
approvazioni e il flusso: proposta → «approvo OB-…» nell'inbox → esecuzione.
Eseguibile: `python test_ponte.py` o `pytest test_ponte.py`.
"""

from __future__ import annotations

import asyncio
import json
import os
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, os.path.dirname(__file__))

from bus_onda import AgenteONDA, BusONDA, CANALE_RISPOSTE, CANALE_EVENTI  # noqa: E402
from test_onda import _FakeRedis                                         # noqa: E402
from motore_autonomo import RaffaAutonomo                                # noqa: E402
import ponte_telegram as ponte                                          # noqa: E402


class _Pubblicatore(AgenteONDA):
    RUOLO = "Test"
    CASELLE = [1]
    CAPACITA = ["pubblica_test"]

    def __init__(self, **kw):
        super().__init__("PUB-001", **kw)
        self.chiamate: list[str] = []

    async def esegui_comando(self, busta):
        self.chiamate.append(busta.payload.get("azione"))
        return {"pubblicato": True}


def test_parsing_approvazioni():
    tmp = Path(tempfile.mkdtemp(prefix="ponte_parse_")) / "inbox.jsonl"
    righe = [
        {"ts": "t1", "da": "Claudio", "testo": "approvo OB-AB12CD"},
        {"ts": "t2", "da": "Claudio", "testo": "no, rifiuto OB-999999"},
        {"ts": "t3", "da": "Claudio", "testo": "che bello il diario"},      # nessun id
        {"ts": "t4", "da": "Claudio", "testo": "ok ob-abcdef grazie"},      # minuscolo
    ]
    tmp.write_text("\n".join(json.dumps(r) for r in righe), encoding="utf-8")
    approvati, rifiutati = ponte.approvazioni_da_inbox(tmp)
    assert approvati == {"OB-AB12CD", "OB-ABCDEF"}, approvati
    assert rifiutati == {"OB-999999"}, rifiutati


async def _scenario_flusso():
    inbox = Path(tempfile.mkdtemp(prefix="ponte_flusso_")) / "inbox.jsonl"

    r = _FakeRedis()
    motore = RaffaAutonomo(bus=BusONDA(r=r), capacita_autonome=set())  # nulla in autonomia
    pub = _Pubblicatore(bus=BusONDA(r=r))
    prima = ponte.collega(motore, path=inbox)     # aggancia notifica + sync

    ob = motore.aggiungi_obiettivo("pubblica_test", "pubblica_online",
                                   descrizione="mettere online", priorita=5.0)

    t_pub = asyncio.create_task(pub.avvia())
    motore.attivo = True
    t_risp = asyncio.create_task(motore.bus.ascolta([CANALE_RISPOSTE], motore._su_risposta))
    t_ev = asyncio.create_task(motore.bus.ascolta([CANALE_EVENTI], motore._su_evento))
    await asyncio.sleep(0.2)

    # 1) inbox vuota → diventa proposta, NON eseguita
    res1 = await motore.esegui(max_cicli=3, prima_di_ogni_ciclo=prima)
    assert ob.id in res1["proposte"], res1
    assert pub.chiamate == [], "eseguito senza approvazione!"

    # 2) Claudio approva da Telegram (simulato: riga nell'inbox)
    inbox.write_text(json.dumps({"ts": "t", "da": "Claudio",
                                 "testo": f"approvo {ob.id}"}) + "\n", encoding="utf-8")
    res2 = await motore.esegui(max_cicli=3, prima_di_ogni_ciclo=prima)
    assert ob.id in res2["fatti"], f"non eseguita dopo approvazione: {res2}"
    assert pub.chiamate == ["pubblica_online"], pub.chiamate

    for t in (t_pub, t_risp, t_ev):
        t.cancel()
    await asyncio.gather(t_pub, t_risp, t_ev, return_exceptions=True)
    return True


def test_flusso_approva_da_telegram():
    assert asyncio.run(asyncio.wait_for(_scenario_flusso(), timeout=10))


if __name__ == "__main__":
    test_parsing_approvazioni()
    test_flusso_approva_da_telegram()
    print("Ponte Telegram ↔ motore — test passati ✓")
