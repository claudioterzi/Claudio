"""
Autonomia nella realtà — con cancello del consenso. Senza Redis (FakeRedis).
- Il motore scrive DAVVERO sul diario (file reale su disco), in autonomia.
- Un'azione esterna ("pubblica_test") resta PROPOSTA finché un umano non
  chiama approva(); solo dopo il motore la esegue (conferma manuale prima di
  ogni esecuzione reale — CLAUDE.md).
Eseguibile: `python test_realta.py` o `pytest test_realta.py`.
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
from agente_diario import DiarioAgente                                   # noqa: E402
from motore_autonomo import RaffaAutonomo                                # noqa: E402


class _Pubblicatore(AgenteONDA):
    """Agente di prova per una capacità SENSIBILE (prefisso 'pubblica')."""
    RUOLO = "Test"
    CASELLE = [1]
    CAPACITA = ["pubblica_test"]

    def __init__(self, **kw):
        super().__init__("PUB-001", **kw)
        self.chiamate: list[str] = []

    async def esegui_comando(self, busta):
        self.chiamate.append(busta.payload.get("azione"))
        return {"pubblicato": True}


async def _scenario_realta():
    tmp = Path(tempfile.mkdtemp(prefix="onda_realta_"))
    diario_file = tmp / "diario.jsonl"

    r = _FakeRedis()
    motore = RaffaAutonomo(bus=BusONDA(r=r), capacita_autonome={"diario"})
    diario = DiarioAgente(bus=BusONDA(r=r), percorso=diario_file)
    pub = _Pubblicatore(bus=BusONDA(r=r))

    ob_diario = motore.aggiungi_obiettivo(
        "diario", "scrivi", descrizione="il sistema annota sé stesso",
        parametri={"testo": "Primo respiro autonomo.", "tag": "nascita"})
    ob_pub = motore.aggiungi_obiettivo(
        "pubblica_test", "pubblica_online",
        descrizione="azione che tocca il mondo fuori", priorita=9.0)

    t1 = asyncio.create_task(diario.avvia())
    t2 = asyncio.create_task(pub.avvia())
    motore.attivo = True
    t3 = asyncio.create_task(motore.bus.ascolta([CANALE_RISPOSTE], motore._su_risposta))
    t4 = asyncio.create_task(motore.bus.ascolta([CANALE_EVENTI], motore._su_evento))
    await asyncio.sleep(0.2)

    # --- autonomia reale: il diario viene scritto davvero ---
    res1 = await motore.esegui(max_cicli=10)
    assert ob_diario.id in res1["fatti"], f"diario non scritto: {res1}"
    assert diario_file.exists(), "il file del diario non esiste!"
    voci = [json.loads(l) for l in diario_file.read_text(encoding="utf-8").splitlines()]
    assert any(v["testo"] == "Primo respiro autonomo." for v in voci), voci

    # --- il cancello: l'azione esterna NON è stata eseguita, è una proposta ---
    assert ob_pub.id in res1["proposte"], f"azione esterna eseguita senza consenso! {res1}"
    assert pub.chiamate == [], "il mondo fuori è stato toccato senza approvazione!"

    # --- consenso umano → poi, e solo poi, esecuzione reale ---
    await motore.approva(ob_pub.id)
    res2 = await motore.esegui(max_cicli=5)
    assert ob_pub.id in res2["fatti"], f"dopo l'approvazione non è stata eseguita: {res2}"
    assert pub.chiamate == ["pubblica_online"], pub.chiamate

    for t in (t1, t2, t3, t4):
        t.cancel()
    await asyncio.gather(t1, t2, t3, t4, return_exceptions=True)
    return True


def test_autonomia_nella_realta():
    assert asyncio.run(asyncio.wait_for(_scenario_realta(), timeout=10))


if __name__ == "__main__":
    test_autonomia_nella_realta()
    print("Autonomia nella realtà (con consenso) — test passato ✓")
