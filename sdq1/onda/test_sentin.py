"""
Test di SENTIN — rilevamento offline sul bus, senza Redis (FakeRedis del
test_onda). Verifica: nessun falso positivo all'avvio, annuncio alla caduta,
forma dell'evento compatibile con RAFFA._su_evento, e ri-armo al ritorno.
Eseguibile: `python test_sentin.py` o `pytest test_sentin.py`.
"""

from __future__ import annotations

import asyncio
import os
import sys
import time

sys.path.insert(0, os.path.dirname(__file__))

from bus_onda import BusONDA, CANALE_EVENTI, chiave_heartbeat  # noqa: E402
from sentin import Sentin                                       # noqa: E402
from raffa_001 import Raffa                                     # noqa: E402
from test_onda import _FakeRedis                                # noqa: E402


async def _batti(r, idn, quando=None):
    await r.set(chiave_heartbeat(idn), str(quando if quando is not None else time.time()))


async def _scenario_sentin():
    r = _FakeRedis()
    sentin = Sentin(bus=BusONDA(r=r), soglia_offline=5.0, intervallo=0.05)

    # un collector cattura ciò che SENTIN pubblica sugli eventi
    visti: list = []

    async def collezziona(canale, busta):
        visti.append(busta)

    t_coll = asyncio.create_task(sentin.bus.ascolta([CANALE_EVENTI], collezziona))
    await asyncio.sleep(0.1)

    # 1) nodo vivo → nessun offline, ma ora è "conosciuto"
    await _batti(r, "WORKER-X")
    assert await sentin._scansiona() == [], "falso positivo su nodo vivo"
    assert "WORKER-X" in sentin._conosciuti

    # 2) nodo mai visto e già assente → nessun annuncio (niente falsi positivi)
    assert await sentin._scansiona() == []

    # 3) il nodo muore (battito scaduto/rimosso) → annuncio una volta sola
    r._kv.pop(chiave_heartbeat("WORKER-X"), None)
    assert await sentin._scansiona() == ["WORKER-X"], "caduta non rilevata"
    assert await sentin._scansiona() == [], "annuncio duplicato"

    await asyncio.sleep(0.1)
    offline_eventi = [b for b in visti
                      if b.payload.get("evento") == "agente_offline"
                      and b.payload.get("dettagli", {}).get("id") == "WORKER-X"]
    assert offline_eventi, "evento agente_offline non pubblicato"
    ev = offline_eventi[0]
    assert ev.tipo == "EVENTO" and ev.destinatario == "*", "forma evento errata"

    # 4) RAFFA accetta l'evento senza errori (contratto §3)
    raffa = Raffa(bus=BusONDA(r=r))
    await raffa._su_evento(CANALE_EVENTI, ev)   # nessun compito pendente → no-op pulito

    # 5) il nodo torna a battere → SENTIN si ri-arma; se ricade, riannuncia
    await _batti(r, "WORKER-X")
    assert await sentin._scansiona() == []
    assert "WORKER-X" not in sentin._offline
    r._kv.pop(chiave_heartbeat("WORKER-X"), None)
    assert await sentin._scansiona() == ["WORKER-X"], "ri-armo fallito"

    t_coll.cancel()
    await asyncio.gather(t_coll, return_exceptions=True)
    return True


def test_sentin():
    assert asyncio.run(asyncio.wait_for(_scenario_sentin(), timeout=10))


if __name__ == "__main__":
    test_sentin()
    print("SENTIN — test passato ✓")
