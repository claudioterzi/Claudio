"""
Test del motore autonomo (RaffaAutonomo) sul bus, senza Redis (FakeRedis) e con
registry SkyID in cartella temporanea. Verifica che il motore DECIDA da solo:
esegue l'obiettivo sicuro con agente vivo, propone (non esegue) quello esterno,
lascia pendente quello senza agente — e si ferma invece di girare a vuoto.
Eseguibile: `python test_motore.py` o `pytest test_motore.py`.
"""

from __future__ import annotations

import asyncio
import os
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from bus_onda import BusONDA, CANALE_RISPOSTE, CANALE_EVENTI  # noqa: E402
from test_onda import _FakeRedis                              # noqa: E402
import skyid                                                   # noqa: E402


async def _scenario_motore():
    tmp = Path(tempfile.mkdtemp(prefix="motore_test_"))
    skyid.SKYID_DIR = tmp
    skyid.REGISTRY_FILE = tmp / "registry.json"

    from agente_skyid import SkyIDAgente       # dopo gli override del registry
    from motore_autonomo import RaffaAutonomo

    r = _FakeRedis()
    # "vola" è in allowlist ma nessun agente la offre; "skyid" ha il suo nodo.
    motore = RaffaAutonomo(bus=BusONDA(r=r), capacita_autonome={"skyid", "vola"})
    nodo = SkyIDAgente(bus=BusONDA(r=r))

    ob_sky = motore.aggiungi_obiettivo("skyid", "registra",
                                       descrizione="registra un'identità",
                                       parametri={"foto": "demo_x.jpg", "nome": "Amara"},
                                       priorita=2.0)
    ob_pub = motore.aggiungi_obiettivo("pubblica_sito", "deploy",
                                       descrizione="mettere online il sito",
                                       priorita=5.0)          # alta, ma ESTERNA → proposta
    ob_vola = motore.aggiungi_obiettivo("vola", "cerca_voli",
                                        descrizione="nessun agente la offre")

    t_nodo = asyncio.create_task(nodo.avvia())
    motore.attivo = True
    t_risp = asyncio.create_task(motore.bus.ascolta([CANALE_RISPOSTE], motore._su_risposta))
    t_ev = asyncio.create_task(motore.bus.ascolta([CANALE_EVENTI], motore._su_evento))
    await asyncio.sleep(0.2)

    resoconto = await motore.esegui(max_cicli=10)

    # il motore ha DECISO ed ESEGUITO l'obiettivo sicuro
    assert ob_sky.id in resoconto["fatti"], f"skyid non eseguito: {resoconto}"
    assert ob_sky.risultato and ob_sky.risultato.get("ok") is True
    assert ob_sky.risultato["identita"]["skyid"].startswith("SKYID-")

    # l'obiettivo ESTERNO non è stato eseguito: è una proposta per l'umano
    assert ob_pub.id in resoconto["proposte"], f"azione esterna eseguita in autonomia! {resoconto}"
    assert [p.id for p in motore.proposte()] == [ob_pub.id]

    # l'obiettivo senza agente resta pendente (azionabile ma non ora)
    assert ob_vola.id in resoconto["pendenti"]

    for t in (t_nodo, t_risp, t_ev):
        t.cancel()
    await asyncio.gather(t_nodo, t_risp, t_ev, return_exceptions=True)
    return True


def test_motore_autonomo():
    assert asyncio.run(asyncio.wait_for(_scenario_motore(), timeout=10))


if __name__ == "__main__":
    test_motore_autonomo()
    print("Motore autonomo — test passato ✓")
