"""
Test: SkyID come capacità del bus ONDA. Nessun Redis richiesto (FakeRedis del
test_onda) e registry su cartella temporanea (nessun tocco allo stato reale).
Eseguibile: `python test_agente_skyid.py` o `pytest test_agente_skyid.py`.
"""

from __future__ import annotations

import asyncio
import os
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from bus_onda import BusONDA, CANALE_RISPOSTE  # noqa: E402
from raffa_001 import Raffa                     # noqa: E402
from test_onda import _FakeRedis                # noqa: E402

import skyid                                     # noqa: E402


async def _scenario_skyid():
    # registry isolato in tmp (gli override sono globali del modulo skyid)
    tmp = Path(tempfile.mkdtemp(prefix="skyid_test_"))
    skyid.SKYID_DIR = tmp
    skyid.REGISTRY_FILE = tmp / "registry.json"

    from agente_skyid import SkyIDAgente        # import dopo gli override

    r = _FakeRedis()
    raffa = Raffa(bus=BusONDA(r=r))
    nodo = SkyIDAgente(bus=BusONDA(r=r))

    t_nodo = asyncio.create_task(nodo.avvia())
    raffa.attivo = True
    t_risp = asyncio.create_task(raffa.bus.ascolta([CANALE_RISPOSTE], raffa._su_risposta))
    await asyncio.sleep(0.2)

    # §5: l'Architetto trova il nodo per capacità
    cand = await raffa.agenti_con_capacita("skyid")
    assert cand == ["SKYID-NODE-001"], f"discovery skyid fallita: {cand}"

    # registra via bus
    reg = await raffa.comanda("skyid", "registra",
                              {"foto": "demo_persona.jpg", "nome": "Amara"})
    assert reg is not None and reg.payload.get("ok") is True, "registrazione fallita"
    codice = reg.payload["identita"]["skyid"]
    assert codice.startswith("SKYID-"), codice

    # verifica via bus: stesso volto → deve riuscire
    ver = await raffa.comanda("skyid", "verifica",
                              {"foto": "demo_persona.jpg", "skyid": codice})
    assert ver is not None and ver.payload.get("verificata") is True, "verifica fallita"

    # verifica con volto diverso → deve fallire
    ko = await raffa.comanda("skyid", "verifica",
                             {"foto": "demo_altro.jpg", "skyid": codice})
    assert ko is not None and ko.payload.get("verificata") is False, "falso positivo!"

    for t in (t_nodo, t_risp):
        t.cancel()
    await asyncio.gather(t_nodo, t_risp, return_exceptions=True)
    return True


def test_skyid_sul_bus():
    assert asyncio.run(asyncio.wait_for(_scenario_skyid(), timeout=10))


if __name__ == "__main__":
    test_skyid_sul_bus()
    print("SkyID sul bus ONDA — test passato ✓")
